"""Study page — flashcard study sessions with SM-2 spaced repetition."""

import streamlit as st
import streamlit.components.v1 as components
from datetime import datetime, timezone

from core.database import get_connection
from core.srs import process_review, map_button_to_quality


# ---------------------------------------------------------------------------
# Card fetching
# ---------------------------------------------------------------------------
def fetch_cards(con, user_id: int, mode: str, limit: int = 20) -> list[dict]:
    """Fetch cards for a study session based on the selected mode."""
    now = datetime.now(timezone.utc)

    if mode == "new":
        rows = con.execute(
            """SELECT w.id, w.dutch, w.english, w.example_nl, w.example_en,
                      w.part_of_speech, w.article, w.frequency_rank
               FROM words w
               LEFT JOIN user_progress up ON w.id = up.word_id AND up.user_id = ?
               WHERE up.id IS NULL
               ORDER BY w.frequency_rank
               LIMIT ?""",
            [user_id, limit],
        ).fetchall()

    elif mode == "review":
        rows = con.execute(
            """SELECT w.id, w.dutch, w.english, w.example_nl, w.example_en,
                      w.part_of_speech, w.article, w.frequency_rank
               FROM words w
               JOIN user_progress up ON w.id = up.word_id AND up.user_id = ?
               WHERE up.next_review_date <= ?
               ORDER BY up.next_review_date
               LIMIT ?""",
            [user_id, now, limit],
        ).fetchall()

    elif mode == "difficult":
        rows = con.execute(
            """SELECT w.id, w.dutch, w.english, w.example_nl, w.example_en,
                      w.part_of_speech, w.article, w.frequency_rank
               FROM words w
               JOIN user_progress up ON w.id = up.word_id AND up.user_id = ?
               WHERE up.easiness_factor < 2.0
               ORDER BY up.easiness_factor
               LIMIT ?""",
            [user_id, limit],
        ).fetchall()

    else:  # mixed
        new_rows = con.execute(
            """SELECT w.id, w.dutch, w.english, w.example_nl, w.example_en,
                      w.part_of_speech, w.article, w.frequency_rank
               FROM words w
               LEFT JOIN user_progress up ON w.id = up.word_id AND up.user_id = ?
               WHERE up.id IS NULL
               ORDER BY w.frequency_rank
               LIMIT ?""",
            [user_id, limit // 2],
        ).fetchall()

        review_rows = con.execute(
            """SELECT w.id, w.dutch, w.english, w.example_nl, w.example_en,
                      w.part_of_speech, w.article, w.frequency_rank
               FROM words w
               JOIN user_progress up ON w.id = up.word_id AND up.user_id = ?
               WHERE up.next_review_date <= ?
               ORDER BY up.next_review_date
               LIMIT ?""",
            [user_id, now, limit - limit // 2],
        ).fetchall()

        rows = list(new_rows) + list(review_rows)

    columns = [
        "id",
        "dutch",
        "english",
        "example_nl",
        "example_en",
        "part_of_speech",
        "article",
        "frequency_rank",
    ]
    return [dict(zip(columns, row)) for row in rows]


# ---------------------------------------------------------------------------
# Review submission
# ---------------------------------------------------------------------------
def submit_review(con, user_id: int, word_id: int, quality: int) -> None:
    """Process a review and update the database."""
    # Get or create progress record
    progress = con.execute(
        "SELECT easiness_factor, interval_days, repetitions FROM user_progress WHERE user_id = ? AND word_id = ?",
        [user_id, word_id],
    ).fetchone()

    if progress:
        current_ef, current_interval, current_reps = progress
    else:
        current_ef, current_interval, current_reps = 2.5, 0, 0
        con.execute(
            "INSERT INTO user_progress (user_id, word_id) VALUES (?, ?)",
            [user_id, word_id],
        )

    result = process_review(quality, current_ef, current_interval, current_reps)

    # Update progress
    is_correct = 1 if quality >= 3 else 0
    con.execute(
        """UPDATE user_progress
           SET easiness_factor = ?,
               interval_days = ?,
               repetitions = ?,
               next_review_date = ?,
               last_review_date = ?,
               status = 'learning',
               times_seen = times_seen + 1,
               times_correct = times_correct + ?
           WHERE user_id = ? AND word_id = ?""",
        [
            result.easiness_factor,
            result.interval_days,
            result.repetitions,
            result.next_review_date,
            datetime.now(timezone.utc),
            is_correct,
            user_id,
            word_id,
        ],
    )

    # Record review in history
    con.execute(
        """INSERT INTO review_history (user_id, word_id, quality, easiness_factor, interval_days)
           VALUES (?, ?, ?, ?, ?)""",
        [user_id, word_id, quality, result.easiness_factor, result.interval_days],
    )


# ---------------------------------------------------------------------------
# Flashcard HTML component (CSS 3D flip on button click via JS)
# ---------------------------------------------------------------------------
def render_flashcard(card: dict, show_answer: bool) -> None:
    """Render a flashcard with Dutch word on front, English + example on back."""
    dutch = card["dutch"]
    article = card.get("article", "")
    display_word = f"{article} {dutch}".strip() if article else dutch
    english = card["english"]
    pos = card.get("part_of_speech", "")
    example_nl = card.get("example_nl", "")
    example_en = card.get("example_en", "")
    freq = card.get("frequency_rank", "")

    if not show_answer:
        # Front of card — show Dutch word
        st.markdown(
            f"""
            <div style="
                background: linear-gradient(135deg, #FF6B00 0%, #FF8A3D 100%);
                border-radius: 16px;
                padding: 3rem 2rem;
                text-align: center;
                color: white;
                min-height: 250px;
                display: flex;
                flex-direction: column;
                justify-content: center;
                align-items: center;
                box-shadow: 0 4px 12px rgba(255, 107, 0, 0.3);
            ">
                <div style="font-size: 0.85rem; opacity: 0.8; margin-bottom: 0.5rem;">
                    #{freq} &middot; {pos}
                </div>
                <div style="font-size: 2.5rem; font-weight: 700; margin-bottom: 0.5rem;">
                    {display_word}
                </div>
                <div style="font-size: 1rem; opacity: 0.7; font-style: italic;">
                    {example_nl if example_nl else ""}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        # Back of card — show English translation + example
        st.markdown(
            f"""
            <div style="
                background: white;
                border: 2px solid #FF6B00;
                border-radius: 16px;
                padding: 3rem 2rem;
                text-align: center;
                min-height: 250px;
                display: flex;
                flex-direction: column;
                justify-content: center;
                align-items: center;
                box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
            ">
                <div style="font-size: 0.85rem; color: #6B7280; margin-bottom: 0.5rem;">
                    #{freq} &middot; {pos}
                </div>
                <div style="font-size: 1.5rem; color: #FF6B00; font-weight: 600; margin-bottom: 0.25rem;">
                    {display_word}
                </div>
                <div style="font-size: 2rem; color: #1E3A5F; font-weight: 700; margin-bottom: 0.75rem;">
                    {english}
                </div>
                <div style="font-size: 0.95rem; color: #6B7280; font-style: italic;">
                    {example_nl if example_nl else ""}<br>
                    {example_en if example_en else ""}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # TTS button using browser Web Speech API
    if show_answer or True:  # Always offer pronunciation
        tts_html = f"""
        <div style="text-align: center; margin-top: 0.5rem;">
            <button onclick="
                var utterance = new SpeechSynthesisUtterance('{dutch}');
                utterance.lang = 'nl-NL';
                utterance.rate = 0.85;
                speechSynthesis.speak(utterance);
            " style="
                background: transparent;
                border: 1px solid #FF6B00;
                color: #FF6B00;
                padding: 0.4rem 1rem;
                border-radius: 8px;
                cursor: pointer;
                font-size: 0.9rem;
            ">
                Hear pronunciation
            </button>
        </div>
        """
        components.html(tts_html, height=55)


# ---------------------------------------------------------------------------
# Session summary
# ---------------------------------------------------------------------------
def render_session_summary(session_results: list[dict]) -> None:
    """Render the summary after completing a study session."""
    total = len(session_results)
    correct = sum(1 for r in session_results if r["quality"] >= 3)
    accuracy = round(correct / total * 100, 1) if total > 0 else 0

    st.markdown(
        f"""
        <div style="text-align: center; padding: 2rem;">
            <h1 style="color: #1E3A5F;">Session Complete!</h1>
            <p style="color: #6B7280; font-size: 1.1rem;">Great work on your study session.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Cards Reviewed", total)
    with col2:
        st.metric("Correct", correct)
    with col3:
        st.metric("Accuracy", f"{accuracy}%")

    st.markdown("<br>", unsafe_allow_html=True)

    # Show individual results
    if session_results:
        st.subheader("Review Details")
        quality_labels = {1: "Again", 2: "Hard", 4: "Good", 5: "Easy"}
        quality_colors = {1: "#EF4444", 2: "#F59E0B", 4: "#10B981", 5: "#3B82F6"}

        for r in session_results:
            label = quality_labels.get(r["quality"], "?")
            color = quality_colors.get(r["quality"], "#6B7280")
            st.markdown(
                f"""
                <div style="display: flex; justify-content: space-between; align-items: center;
                            padding: 0.5rem 1rem; border-bottom: 1px solid #F3F4F6;">
                    <span style="font-weight: 600; color: #1E3A5F;">{r["dutch"]}</span>
                    <span style="color: #6B7280;">{r["english"]}</span>
                    <span style="color: {color}; font-weight: 600;">{label}</span>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("Back to Dashboard", use_container_width=True, type="primary"):
        # Clear study session state
        st.session_state.study_cards = None
        st.session_state.study_index = 0
        st.session_state.study_results = []
        st.session_state.show_answer = False
        st.switch_page("pages/dashboard.py")


# ---------------------------------------------------------------------------
# Main render
# ---------------------------------------------------------------------------
def render():
    """Render the study page."""
    con = get_connection()
    user_id = st.session_state.user_id

    # Initialize study session state
    if "study_mode" not in st.session_state:
        st.session_state.study_mode = "mixed"
    if "study_cards" not in st.session_state:
        st.session_state.study_cards = None
    if "study_index" not in st.session_state:
        st.session_state.study_index = 0
    if "study_results" not in st.session_state:
        st.session_state.study_results = []
    if "show_answer" not in st.session_state:
        st.session_state.show_answer = False

    # Mode selection header
    mode = st.session_state.study_mode
    mode_labels = {
        "new": "New Words",
        "review": "Review Due",
        "mixed": "Mixed Practice",
        "difficult": "Difficult Words",
    }

    st.markdown(
        f"""
        <h1 style="color: #1E3A5F; margin-bottom: 0;">Study: {mode_labels.get(mode, "Study")}</h1>
        """,
        unsafe_allow_html=True,
    )

    # Mode picker (allows switching without going back to dashboard)
    col_modes = st.columns(4)
    modes = ["new", "review", "mixed", "difficult"]
    for i, m in enumerate(modes):
        with col_modes[i]:
            is_active = m == mode
            btn_type = "primary" if is_active else "secondary"
            if st.button(
                mode_labels[m], key=f"mode_{m}", use_container_width=True, type=btn_type
            ):
                st.session_state.study_mode = m
                st.session_state.study_cards = None
                st.session_state.study_index = 0
                st.session_state.study_results = []
                st.session_state.show_answer = False
                st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)

    # Fetch cards if not loaded
    if st.session_state.study_cards is None:
        cards = fetch_cards(con, user_id, mode)
        if not cards:
            st.info(
                "No cards available for this mode. "
                + (
                    "Try reviewing due cards or mixed practice."
                    if mode == "new"
                    else "Try studying new words or mixed practice."
                )
            )
            if st.button("Back to Dashboard", type="primary"):
                st.switch_page("pages/dashboard.py")
            return
        st.session_state.study_cards = cards
        st.session_state.study_index = 0
        st.session_state.study_results = []
        st.session_state.show_answer = False

    cards = st.session_state.study_cards
    idx = st.session_state.study_index

    # Session complete — show summary
    if idx >= len(cards):
        render_session_summary(st.session_state.study_results)
        return

    card = cards[idx]

    # Progress indicator
    st.progress((idx) / len(cards), text=f"Card {idx + 1} of {len(cards)}")

    # Render flashcard
    render_flashcard(card, st.session_state.show_answer)

    # Controls
    if not st.session_state.show_answer:
        # Show answer button
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("Show Answer", use_container_width=True, type="primary"):
            st.session_state.show_answer = True
            st.rerun()
    else:
        # Review quality buttons
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown(
            '<p style="text-align: center; color: #6B7280; margin-bottom: 0.5rem;">How well did you know this word?</p>',
            unsafe_allow_html=True,
        )

        b1, b2, b3, b4 = st.columns(4)

        with b1:
            if st.button(
                "Again", use_container_width=True, help="Complete failure — reset card"
            ):
                _submit_and_advance(con, user_id, card, "again")
        with b2:
            if st.button(
                "Hard", use_container_width=True, help="Incorrect but recognized"
            ):
                _submit_and_advance(con, user_id, card, "hard")
        with b3:
            if st.button(
                "Good", use_container_width=True, help="Correct with hesitation"
            ):
                _submit_and_advance(con, user_id, card, "good")
        with b4:
            if st.button("Easy", use_container_width=True, help="Perfect recall"):
                _submit_and_advance(con, user_id, card, "easy")


def _submit_and_advance(con, user_id: int, card: dict, button: str) -> None:
    """Submit a review, record the result, and advance to the next card."""
    quality = map_button_to_quality(button)
    submit_review(con, user_id, card["id"], quality)

    st.session_state.study_results.append(
        {
            "dutch": card["dutch"],
            "english": card["english"],
            "quality": quality,
        }
    )
    st.session_state.study_index += 1
    st.session_state.show_answer = False
    st.rerun()
