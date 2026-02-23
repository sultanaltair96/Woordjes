"""Study session state — flashcard fetching, review, and session tracking."""

from datetime import datetime, timezone
from typing import Optional

import reflex as rx

from woordjes.core.database import get_connection
from woordjes.core.srs import process_review, map_button_to_quality


class StudyState(rx.State):
    """Manages flashcard study sessions with SM-2 spaced repetition."""

    # Study mode and cards
    study_mode: str = "new"
    cards: list[dict] = []
    current_index: int = 0
    is_flipped: bool = False
    session_active: bool = False

    # Session tracking
    cards_studied: int = 0
    cards_correct: int = 0
    session_results: list[dict] = []

    # Current card data (populated from cards list)
    current_dutch: str = ""
    current_english: str = ""
    current_example_nl: str = ""
    current_example_en: str = ""
    current_pos: str = ""
    current_article: str = ""
    current_word_id: int = 0
    current_frequency: int = 0

    @rx.event
    def set_mode(self, mode: str):
        """Set the study mode."""
        self.study_mode = mode

    @rx.event
    def start_session(self):
        """Fetch cards for the selected study mode and start the session."""
        from woordjes.state.auth_state import AuthState

        auth = self.get_state(AuthState)
        if not auth.is_authenticated:
            return rx.redirect("/login")

        con = get_connection()
        user_id = auth.user_id
        now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")

        if self.study_mode == "new":
            rows = con.execute(
                """
                SELECT w.id, w.dutch, w.english, w.example_nl, w.example_en,
                       w.part_of_speech, w.article, w.frequency_rank
                FROM words w
                LEFT JOIN user_progress up ON w.id = up.word_id AND up.user_id = ?
                WHERE up.id IS NULL
                ORDER BY w.frequency_rank ASC
                LIMIT 20
            """,
                [user_id],
            ).fetchall()
        elif self.study_mode == "review":
            rows = con.execute(
                """
                SELECT w.id, w.dutch, w.english, w.example_nl, w.example_en,
                       w.part_of_speech, w.article, w.frequency_rank
                FROM words w
                JOIN user_progress up ON w.id = up.word_id AND up.user_id = ?
                WHERE up.next_review_date <= ?
                ORDER BY up.next_review_date ASC
                LIMIT 20
            """,
                [user_id, now],
            ).fetchall()
        elif self.study_mode == "difficult":
            rows = con.execute(
                """
                SELECT w.id, w.dutch, w.english, w.example_nl, w.example_en,
                       w.part_of_speech, w.article, w.frequency_rank
                FROM words w
                JOIN user_progress up ON w.id = up.word_id AND up.user_id = ?
                WHERE up.easiness_factor < 2.0
                ORDER BY up.easiness_factor ASC
                LIMIT 20
            """,
                [user_id],
            ).fetchall()
        else:
            # Mixed mode: combine due and new
            due_rows = con.execute(
                """
                SELECT w.id, w.dutch, w.english, w.example_nl, w.example_en,
                       w.part_of_speech, w.article, w.frequency_rank
                FROM words w
                JOIN user_progress up ON w.id = up.word_id AND up.user_id = ?
                WHERE up.next_review_date <= ?
                ORDER BY up.next_review_date ASC
                LIMIT 10
            """,
                [user_id, now],
            ).fetchall()
            new_rows = con.execute(
                """
                SELECT w.id, w.dutch, w.english, w.example_nl, w.example_en,
                       w.part_of_speech, w.article, w.frequency_rank
                FROM words w
                LEFT JOIN user_progress up ON w.id = up.word_id AND up.user_id = ?
                WHERE up.id IS NULL
                ORDER BY w.frequency_rank ASC
                LIMIT 10
            """,
                [user_id],
            ).fetchall()
            rows = list(due_rows) + list(new_rows)

        self.cards = [
            {
                "word_id": r[0],
                "dutch": r[1],
                "english": r[2],
                "example_nl": r[3] or "",
                "example_en": r[4] or "",
                "pos": r[5] or "",
                "article": r[6] or "",
                "frequency": r[7],
            }
            for r in rows
        ]

        self.current_index = 0
        self.cards_studied = 0
        self.cards_correct = 0
        self.session_results = []
        self.is_flipped = False
        self.session_active = True
        self._load_current_card()

    def _load_current_card(self):
        """Populate current card fields from the cards list."""
        if self.current_index < len(self.cards):
            card = self.cards[self.current_index]
            self.current_dutch = card["dutch"]
            self.current_english = card["english"]
            self.current_example_nl = card["example_nl"]
            self.current_example_en = card["example_en"]
            self.current_pos = card["pos"]
            self.current_article = card["article"]
            self.current_word_id = card["word_id"]
            self.current_frequency = card["frequency"]
        else:
            self.session_active = False

    @rx.event
    def flip_card(self):
        """Toggle the card between front and back."""
        self.is_flipped = not self.is_flipped

    @rx.event
    def submit_review(self, button: str):
        """Process a review rating and advance to the next card."""
        from woordjes.state.auth_state import AuthState

        auth = self.get_state(AuthState)
        if not auth.is_authenticated:
            return

        quality = map_button_to_quality(button)
        con = get_connection()
        user_id = auth.user_id
        word_id = self.current_word_id

        # Get current progress or create new entry
        progress = con.execute(
            """SELECT easiness_factor, interval_days, repetitions
               FROM user_progress
               WHERE user_id = ? AND word_id = ?""",
            [user_id, word_id],
        ).fetchone()

        if progress is None:
            current_ef = 2.5
            current_interval = 0
            current_reps = 0
        else:
            current_ef = progress[0]
            current_interval = progress[1]
            current_reps = progress[2]

        # Run SM-2 algorithm
        result = process_review(quality, current_ef, current_interval, current_reps)

        # Determine status
        if quality >= 3:
            status = "learned" if result.repetitions >= 2 else "learning"
        else:
            status = "learning"

        is_correct = quality >= 3

        # Upsert user_progress
        if progress is None:
            con.execute(
                """INSERT INTO user_progress
                   (user_id, word_id, easiness_factor, interval_days, repetitions,
                    next_review_date, last_review_date, status, times_seen, times_correct)
                   VALUES (?, ?, ?, ?, ?, ?, current_timestamp, ?, 1, ?)""",
                [
                    user_id,
                    word_id,
                    result.easiness_factor,
                    result.interval_days,
                    result.repetitions,
                    result.next_review_date.strftime("%Y-%m-%d %H:%M:%S"),
                    status,
                    1 if is_correct else 0,
                ],
            )
        else:
            con.execute(
                """UPDATE user_progress
                   SET easiness_factor = ?, interval_days = ?, repetitions = ?,
                       next_review_date = ?, last_review_date = current_timestamp,
                       status = ?, times_seen = times_seen + 1,
                       times_correct = times_correct + ?
                   WHERE user_id = ? AND word_id = ?""",
                [
                    result.easiness_factor,
                    result.interval_days,
                    result.repetitions,
                    result.next_review_date.strftime("%Y-%m-%d %H:%M:%S"),
                    status,
                    1 if is_correct else 0,
                    user_id,
                    word_id,
                ],
            )

        # Record in review history
        con.execute(
            """INSERT INTO review_history
               (user_id, word_id, quality, easiness_factor, interval_days)
               VALUES (?, ?, ?, ?, ?)""",
            [user_id, word_id, quality, result.easiness_factor, result.interval_days],
        )

        # Track session results
        self.cards_studied += 1
        if is_correct:
            self.cards_correct += 1

        self.session_results.append(
            {
                "dutch": self.current_dutch,
                "english": self.current_english,
                "quality": button,
                "correct": is_correct,
            }
        )

        # Advance to next card
        self.current_index += 1
        self.is_flipped = False
        self._load_current_card()

    @rx.event
    def end_session(self):
        """End the current study session and return to mode selection."""
        self.session_active = False
        self.cards = []
        self.current_index = 0
        self.is_flipped = False

    @rx.var(cache=True)
    def has_cards(self) -> bool:
        """Whether there are cards available."""
        return len(self.cards) > 0

    @rx.var(cache=True)
    def total_cards(self) -> int:
        """Total cards in current session."""
        return len(self.cards)

    @rx.var(cache=True)
    def progress_pct(self) -> int:
        """Progress percentage through the session."""
        if len(self.cards) == 0:
            return 0
        return int((self.current_index / len(self.cards)) * 100)

    @rx.var(cache=True)
    def session_complete(self) -> bool:
        """Whether all cards have been reviewed."""
        return self.current_index >= len(self.cards) and len(self.cards) > 0

    @rx.var(cache=True)
    def accuracy_pct(self) -> int:
        """Session accuracy as a percentage."""
        if self.cards_studied == 0:
            return 0
        return int((self.cards_correct / self.cards_studied) * 100)
