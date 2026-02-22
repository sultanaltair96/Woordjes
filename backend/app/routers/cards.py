from datetime import datetime, timedelta, timezone
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
import duckdb

from app.core.database import get_db
from app.routers.auth import get_current_user
from app.models.schemas import (
    CardOut,
    WordOut,
    ReviewRequest,
    ReviewResponse,
    StatsResponse,
    StudySessionRequest,
)
from app.services.srs import map_button_to_quality, process_review

router = APIRouter(prefix="/cards", tags=["cards"])


def _row_to_card(row: tuple) -> CardOut:
    return CardOut(
        word=WordOut(
            id=row[0],
            dutch=row[1],
            english=row[2],
            example_nl=row[3],
            example_en=row[4],
            part_of_speech=row[5],
            frequency_rank=row[6],
            article=row[7],
        ),
        easiness_factor=row[8] if row[8] is not None else 2.5,
        interval_days=row[9] if row[9] is not None else 0,
        repetitions=row[10] if row[10] is not None else 0,
        status=row[11] if row[11] is not None else "new",
        times_seen=row[12] if row[12] is not None else 0,
        times_correct=row[13] if row[13] is not None else 0,
    )


CARD_SELECT = """
    SELECT w.id, w.dutch, w.english, w.example_nl, w.example_en,
           w.part_of_speech, w.frequency_rank, w.article,
           p.easiness_factor, p.interval_days, p.repetitions,
           p.status, p.times_seen, p.times_correct
    FROM words w
    LEFT JOIN user_progress p ON w.id = p.word_id AND p.user_id = ?
"""


def _apply_filters(
    base_query: str,
    params: list,
    pos_filter: Optional[str] = None,
    freq_min: Optional[int] = None,
    freq_max: Optional[int] = None,
) -> tuple[str, list]:
    if pos_filter:
        base_query += " AND w.part_of_speech = ?"
        params.append(pos_filter)
    if freq_min is not None:
        base_query += " AND w.frequency_rank >= ?"
        params.append(freq_min)
    if freq_max is not None:
        base_query += " AND w.frequency_rank <= ?"
        params.append(freq_max)
    return base_query, params


@router.post("/study", response_model=list[CardOut])
def get_study_session(
    req: StudySessionRequest,
    user: dict = Depends(get_current_user),
    db: duckdb.DuckDBPyConnection = Depends(get_db),
):
    user_id = user["id"]
    now = datetime.now(timezone.utc)

    if req.mode == "new":
        query = CARD_SELECT + " WHERE (p.status IS NULL OR p.status = 'new')"
        params = [user_id]
        query, params = _apply_filters(
            query, params, req.pos_filter, req.freq_min, req.freq_max
        )
        query += " ORDER BY w.frequency_rank ASC LIMIT ?"
        params.append(req.limit)

    elif req.mode == "review":
        query = CARD_SELECT + " WHERE p.status = 'learning' AND p.next_review_date <= ?"
        params = [user_id, now]
        query, params = _apply_filters(
            query, params, req.pos_filter, req.freq_min, req.freq_max
        )
        query += " ORDER BY p.next_review_date ASC LIMIT ?"
        params.append(req.limit)

    elif req.mode == "difficult":
        query = (
            CARD_SELECT + " WHERE p.status = 'learning' AND p.easiness_factor <= 1.8"
        )
        params = [user_id]
        query, params = _apply_filters(
            query, params, req.pos_filter, req.freq_min, req.freq_max
        )
        query += " ORDER BY p.easiness_factor ASC LIMIT ?"
        params.append(req.limit)

    elif req.mode == "mixed":
        due_query = (
            CARD_SELECT + " WHERE p.status = 'learning' AND p.next_review_date <= ?"
        )
        due_params = [user_id, now]
        due_query, due_params = _apply_filters(
            due_query, due_params, req.pos_filter, req.freq_min, req.freq_max
        )
        half = req.limit // 2
        due_query += f" ORDER BY p.next_review_date ASC LIMIT {half}"

        new_query = CARD_SELECT + " WHERE (p.status IS NULL OR p.status = 'new')"
        new_params = [user_id]
        new_query, new_params = _apply_filters(
            new_query, new_params, req.pos_filter, req.freq_min, req.freq_max
        )
        remainder = req.limit - half
        new_query += f" ORDER BY w.frequency_rank ASC LIMIT {remainder}"

        due_rows = db.execute(due_query, due_params).fetchall()
        new_rows = db.execute(new_query, new_params).fetchall()
        return [_row_to_card(r) for r in due_rows + new_rows]
    else:
        raise HTTPException(status_code=400, detail=f"Unknown mode: {req.mode}")

    rows = db.execute(query, params).fetchall()
    return [_row_to_card(r) for r in rows]


@router.post("/review", response_model=ReviewResponse)
def submit_review(
    req: ReviewRequest,
    user: dict = Depends(get_current_user),
    db: duckdb.DuckDBPyConnection = Depends(get_db),
):
    user_id = user["id"]
    quality = map_button_to_quality(req.quality)

    progress = db.execute(
        "SELECT easiness_factor, interval_days, repetitions, times_seen, times_correct "
        "FROM user_progress WHERE user_id = ? AND word_id = ?",
        [user_id, req.word_id],
    ).fetchone()

    if progress:
        current_ef, current_interval, current_reps, seen, correct = progress
    else:
        current_ef, current_interval, current_reps, seen, correct = 2.5, 0, 0, 0, 0

    result = process_review(quality, current_ef, current_interval, current_reps)

    new_seen = seen + 1
    new_correct = correct + (1 if quality >= 3 else 0)
    now = datetime.now(timezone.utc)

    if progress:
        db.execute(
            """UPDATE user_progress
               SET easiness_factor = ?, interval_days = ?, repetitions = ?,
                   next_review_date = ?, last_review_date = ?,
                   status = 'learning', times_seen = ?, times_correct = ?
               WHERE user_id = ? AND word_id = ?""",
            [
                result.easiness_factor,
                result.interval_days,
                result.repetitions,
                result.next_review_date,
                now,
                new_seen,
                new_correct,
                user_id,
                req.word_id,
            ],
        )
    else:
        db.execute(
            """INSERT INTO user_progress
               (user_id, word_id, easiness_factor, interval_days, repetitions,
                next_review_date, last_review_date, status, times_seen, times_correct)
               VALUES (?, ?, ?, ?, ?, ?, ?, 'learning', ?, ?)""",
            [
                user_id,
                req.word_id,
                result.easiness_factor,
                result.interval_days,
                result.repetitions,
                result.next_review_date,
                now,
                new_seen,
                new_correct,
            ],
        )

    db.execute(
        """INSERT INTO review_history
           (user_id, word_id, quality, easiness_factor, interval_days)
           VALUES (?, ?, ?, ?, ?)""",
        [user_id, req.word_id, quality, result.easiness_factor, result.interval_days],
    )

    return ReviewResponse(
        word_id=req.word_id,
        new_easiness_factor=result.easiness_factor,
        new_interval_days=result.interval_days,
        new_repetitions=result.repetitions,
        next_review_date=result.next_review_date,
    )


@router.get("/stats", response_model=StatsResponse)
def get_stats(
    user: dict = Depends(get_current_user),
    db: duckdb.DuckDBPyConnection = Depends(get_db),
):
    user_id = user["id"]
    now = datetime.now(timezone.utc)
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    tomorrow_end = today_start + timedelta(days=1)

    total_words = db.execute("SELECT COUNT(*) FROM words").fetchone()[0]

    learned = db.execute(
        "SELECT COUNT(*) FROM user_progress WHERE user_id = ? AND status = 'learning' AND repetitions >= 3",
        [user_id],
    ).fetchone()[0]

    in_progress = db.execute(
        "SELECT COUNT(*) FROM user_progress WHERE user_id = ? AND status = 'learning' AND repetitions < 3",
        [user_id],
    ).fetchone()[0]

    words_new = total_words - learned - in_progress

    due_today = db.execute(
        "SELECT COUNT(*) FROM user_progress WHERE user_id = ? AND next_review_date <= ?",
        [user_id, now],
    ).fetchone()[0]

    due_tomorrow = db.execute(
        "SELECT COUNT(*) FROM user_progress WHERE user_id = ? AND next_review_date <= ?",
        [user_id, tomorrow_end],
    ).fetchone()[0]

    avg_ef_row = db.execute(
        "SELECT AVG(easiness_factor) FROM user_progress WHERE user_id = ? AND status = 'learning'",
        [user_id],
    ).fetchone()
    avg_ef = round(avg_ef_row[0], 2) if avg_ef_row[0] else 2.5

    total_seen = (
        db.execute(
            "SELECT SUM(times_seen) FROM user_progress WHERE user_id = ?", [user_id]
        ).fetchone()[0]
        or 0
    )
    total_correct = (
        db.execute(
            "SELECT SUM(times_correct) FROM user_progress WHERE user_id = ?", [user_id]
        ).fetchone()[0]
        or 0
    )
    retention = round(total_correct / total_seen * 100, 1) if total_seen > 0 else 0.0

    reviews_today = db.execute(
        "SELECT COUNT(*) FROM review_history WHERE user_id = ? AND reviewed_at >= ?",
        [user_id, today_start],
    ).fetchone()[0]

    total_reviews = db.execute(
        "SELECT COUNT(*) FROM review_history WHERE user_id = ?", [user_id]
    ).fetchone()[0]

    streak = _calculate_streak(db, user_id)

    return StatsResponse(
        total_words=total_words,
        words_learned=learned,
        words_in_progress=in_progress,
        words_new=words_new,
        due_today=due_today,
        due_tomorrow=due_tomorrow,
        average_easiness=avg_ef,
        retention_rate=retention,
        current_streak=streak,
        reviews_today=reviews_today,
        total_reviews=total_reviews,
    )


def _calculate_streak(db: duckdb.DuckDBPyConnection, user_id: int) -> int:
    rows = db.execute(
        """SELECT DISTINCT CAST(reviewed_at AS DATE) as review_date
           FROM review_history WHERE user_id = ?
           ORDER BY review_date DESC LIMIT 365""",
        [user_id],
    ).fetchall()

    if not rows:
        return 0

    streak = 0
    today = datetime.now(timezone.utc).date()

    for i, (review_date,) in enumerate(rows):
        expected = today - timedelta(days=i)
        if review_date == expected:
            streak += 1
        else:
            break

    return streak


@router.get("/words", response_model=list[WordOut])
def list_words(
    pos: Optional[str] = Query(None),
    freq_min: int = Query(1, ge=1),
    freq_max: int = Query(2000, le=2000),
    offset: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    db: duckdb.DuckDBPyConnection = Depends(get_db),
):
    query = "SELECT id, dutch, english, example_nl, example_en, part_of_speech, frequency_rank, article FROM words WHERE frequency_rank BETWEEN ? AND ?"
    params: list = [freq_min, freq_max]

    if pos:
        query += " AND part_of_speech = ?"
        params.append(pos)

    query += " ORDER BY frequency_rank ASC LIMIT ? OFFSET ?"
    params.extend([limit, offset])

    rows = db.execute(query, params).fetchall()
    return [
        WordOut(
            id=r[0],
            dutch=r[1],
            english=r[2],
            example_nl=r[3],
            example_en=r[4],
            part_of_speech=r[5],
            frequency_rank=r[6],
            article=r[7],
        )
        for r in rows
    ]
