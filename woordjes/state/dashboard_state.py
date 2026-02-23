"""Dashboard state — statistics, streaks, and chart data."""

from datetime import datetime, timezone, timedelta

import reflex as rx

from woordjes.core.database import get_connection


class DashboardState(rx.State):
    """Manages dashboard statistics and chart data."""

    # Stats
    total_words: int = 2000
    words_learned: int = 0
    words_learning: int = 0
    words_new: int = 0
    due_today: int = 0
    current_streak: int = 0
    total_reviews: int = 0
    avg_accuracy: int = 0

    # Chart data
    weekly_data: list[dict] = []
    pos_distribution: list[dict] = []

    @rx.event
    def load_stats(self):
        """Load all dashboard statistics from the database."""
        from woordjes.state.auth_state import AuthState

        auth = self.get_state(AuthState)
        if not auth.is_authenticated:
            return rx.redirect("/login")

        con = get_connection()
        user_id = auth.user_id
        now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")

        # Total words
        self.total_words = con.execute("SELECT COUNT(*) FROM words").fetchone()[0]

        # Words by status
        status_rows = con.execute(
            """
            SELECT status, COUNT(*) FROM user_progress
            WHERE user_id = ? GROUP BY status
        """,
            [user_id],
        ).fetchall()

        self.words_learned = 0
        self.words_learning = 0
        for status, count in status_rows:
            if status == "learned":
                self.words_learned = count
            elif status == "learning":
                self.words_learning = count

        self.words_new = self.total_words - self.words_learned - self.words_learning

        # Due today
        self.due_today = con.execute(
            """
            SELECT COUNT(*) FROM user_progress
            WHERE user_id = ? AND next_review_date <= ?
        """,
            [user_id, now],
        ).fetchone()[0]

        # Total reviews
        self.total_reviews = con.execute(
            """
            SELECT COUNT(*) FROM review_history WHERE user_id = ?
        """,
            [user_id],
        ).fetchone()[0]

        # Average accuracy
        if self.total_reviews > 0:
            correct = con.execute(
                """
                SELECT COUNT(*) FROM review_history
                WHERE user_id = ? AND quality >= 3
            """,
                [user_id],
            ).fetchone()[0]
            self.avg_accuracy = int((correct / self.total_reviews) * 100)
        else:
            self.avg_accuracy = 0

        # Current streak (consecutive days with reviews)
        self.current_streak = self._calculate_streak(con, user_id)

        # Weekly review chart data
        self._load_weekly_data(con, user_id)

        # Part-of-speech distribution
        self._load_pos_distribution(con, user_id)

    def _calculate_streak(self, con, user_id: int) -> int:
        """Calculate consecutive days with at least one review."""
        rows = con.execute(
            """
            SELECT DISTINCT CAST(reviewed_at AS DATE) as review_date
            FROM review_history
            WHERE user_id = ?
            ORDER BY review_date DESC
        """,
            [user_id],
        ).fetchall()

        if not rows:
            return 0

        streak = 0
        today = datetime.now(timezone.utc).date()

        for row in rows:
            review_date = row[0]
            expected = today - timedelta(days=streak)
            if review_date == expected:
                streak += 1
            else:
                break

        return streak

    def _load_weekly_data(self, con, user_id: int):
        """Load review counts for the past 7 days."""
        today = datetime.now(timezone.utc).date()
        data = []

        for i in range(6, -1, -1):
            day = today - timedelta(days=i)
            day_str = day.strftime("%Y-%m-%d")
            next_day = day + timedelta(days=1)
            next_day_str = next_day.strftime("%Y-%m-%d")

            count = con.execute(
                """
                SELECT COUNT(*) FROM review_history
                WHERE user_id = ? AND reviewed_at >= ? AND reviewed_at < ?
            """,
                [user_id, day_str, next_day_str],
            ).fetchone()[0]

            data.append(
                {
                    "day": day.strftime("%a"),
                    "reviews": count,
                }
            )

        self.weekly_data = data

    def _load_pos_distribution(self, con, user_id: int):
        """Load part-of-speech distribution for learned words."""
        rows = con.execute(
            """
            SELECT w.part_of_speech, COUNT(*) as cnt
            FROM user_progress up
            JOIN words w ON up.word_id = w.id
            WHERE up.user_id = ? AND w.part_of_speech != ''
            GROUP BY w.part_of_speech
            ORDER BY cnt DESC
            LIMIT 8
        """,
            [user_id],
        ).fetchall()

        colors = [
            "#FF6B00",
            "#1E3A5F",
            "#4CAF50",
            "#FF9800",
            "#9C27B0",
            "#00BCD4",
            "#F44336",
            "#795548",
        ]

        self.pos_distribution = [
            {"name": r[0], "value": r[1], "fill": colors[i % len(colors)]}
            for i, r in enumerate(rows)
        ]
