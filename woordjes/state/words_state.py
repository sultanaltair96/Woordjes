"""Words list state — browsing, filtering, and pagination."""

from typing import Optional

import reflex as rx

from woordjes.core.database import get_connection


class WordsState(rx.State):
    """Manages the word list browser with search, filters, and pagination."""

    # Filter state
    search_query: str = ""
    pos_filter: str = "all"
    status_filter: str = "all"

    # Pagination
    page: int = 1
    per_page: int = 25
    total_words_count: int = 0

    # Word data
    words_list: list[dict] = []

    # Detail view
    selected_word: dict = {}
    show_detail: bool = False

    @rx.event
    def load_words(self):
        """Fetch words with current filters and pagination."""
        from woordjes.state.auth_state import AuthState

        auth = self.get_state(AuthState)
        if not auth.is_authenticated:
            return rx.redirect("/login")

        con = get_connection()
        user_id = auth.user_id

        # Build WHERE clause
        conditions = []
        params: list = []

        if self.search_query.strip():
            conditions.append("(LOWER(w.dutch) LIKE ? OR LOWER(w.english) LIKE ?)")
            q = f"%{self.search_query.strip().lower()}%"
            params.extend([q, q])

        if self.pos_filter != "all":
            conditions.append("w.part_of_speech = ?")
            params.append(self.pos_filter)

        if self.status_filter == "new":
            conditions.append("up.id IS NULL")
        elif self.status_filter == "learning":
            conditions.append("up.status = 'learning'")
        elif self.status_filter == "learned":
            conditions.append("up.status = 'learned'")

        where = "WHERE " + " AND ".join(conditions) if conditions else ""

        # Count total
        count_sql = f"""
            SELECT COUNT(*)
            FROM words w
            LEFT JOIN user_progress up ON w.id = up.word_id AND up.user_id = ?
            {where}
        """
        count_params = [user_id] + params
        self.total_words_count = con.execute(count_sql, count_params).fetchone()[0]

        # Fetch page
        offset = (self.page - 1) * self.per_page
        query_sql = f"""
            SELECT w.id, w.dutch, w.english, w.part_of_speech, w.frequency_rank,
                   w.article, COALESCE(up.status, 'new') as status,
                   COALESCE(up.easiness_factor, 2.5) as ef,
                   COALESCE(up.times_seen, 0) as times_seen
            FROM words w
            LEFT JOIN user_progress up ON w.id = up.word_id AND up.user_id = ?
            {where}
            ORDER BY w.frequency_rank ASC
            LIMIT ? OFFSET ?
        """
        query_params = [user_id] + params + [self.per_page, offset]
        rows = con.execute(query_sql, query_params).fetchall()

        self.words_list = [
            {
                "id": r[0],
                "dutch": r[1],
                "english": r[2],
                "pos": r[3] or "",
                "frequency": r[4],
                "article": r[5] or "",
                "status": r[6],
                "ef": round(r[7], 2),
                "times_seen": r[8],
            }
            for r in rows
        ]

    @rx.event
    def set_search(self, value: str):
        """Update search query and reload."""
        self.search_query = value
        self.page = 1
        return WordsState.load_words

    @rx.event
    def set_pos_filter(self, value: str):
        """Update part-of-speech filter and reload."""
        self.pos_filter = value
        self.page = 1
        return WordsState.load_words

    @rx.event
    def set_status_filter(self, value: str):
        """Update status filter and reload."""
        self.status_filter = value
        self.page = 1
        return WordsState.load_words

    @rx.event
    def next_page(self):
        """Go to the next page."""
        max_page = max(1, (self.total_words_count + self.per_page - 1) // self.per_page)
        if self.page < max_page:
            self.page += 1
            return WordsState.load_words

    @rx.event
    def prev_page(self):
        """Go to the previous page."""
        if self.page > 1:
            self.page -= 1
            return WordsState.load_words

    @rx.event
    def show_word_detail(self, word_id: int):
        """Show detailed information for a word."""
        from woordjes.state.auth_state import AuthState

        auth = self.get_state(AuthState)
        con = get_connection()

        row = con.execute(
            """
            SELECT w.id, w.dutch, w.english, w.example_nl, w.example_en,
                   w.part_of_speech, w.article, w.frequency_rank,
                   COALESCE(up.status, 'new') as status,
                   COALESCE(up.easiness_factor, 2.5) as ef,
                   COALESCE(up.interval_days, 0) as interval_days,
                   COALESCE(up.repetitions, 0) as repetitions,
                   COALESCE(up.times_seen, 0) as times_seen,
                   COALESCE(up.times_correct, 0) as times_correct
            FROM words w
            LEFT JOIN user_progress up ON w.id = up.word_id AND up.user_id = ?
            WHERE w.id = ?
        """,
            [auth.user_id, word_id],
        ).fetchone()

        if row:
            self.selected_word = {
                "id": row[0],
                "dutch": row[1],
                "english": row[2],
                "example_nl": row[3] or "",
                "example_en": row[4] or "",
                "pos": row[5] or "",
                "article": row[6] or "",
                "frequency": row[7],
                "status": row[8],
                "ef": round(row[9], 2),
                "interval": row[10],
                "repetitions": row[11],
                "times_seen": row[12],
                "times_correct": row[13],
            }
            self.show_detail = True

    @rx.event
    def close_detail(self):
        """Close the word detail view."""
        self.show_detail = False
        self.selected_word = {}

    @rx.var(cache=True)
    def total_pages(self) -> int:
        """Total number of pages."""
        return max(1, (self.total_words_count + self.per_page - 1) // self.per_page)

    @rx.var(cache=True)
    def page_info(self) -> str:
        """Current page info string."""
        return f"Page {self.page} of {self.total_pages}"
