"""Word list page — browse, search, and filter all 2000 Dutch words."""

import streamlit as st
from datetime import datetime, timezone

from core.database import get_connection


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
ITEMS_PER_PAGE = 25


# ---------------------------------------------------------------------------
# Data fetching
# ---------------------------------------------------------------------------
def fetch_words(
    con,
    user_id: int,
    search: str = "",
    pos_filter: str = "All",
    status_filter: str = "All",
    page: int = 1,
) -> tuple[list[dict], int]:
    """Fetch paginated word list with filters. Returns (rows, total_count)."""
    offset = (page - 1) * ITEMS_PER_PAGE

    # Build WHERE clauses
    conditions = []
    params = [user_id]

    if search:
        conditions.append("(LOWER(w.dutch) LIKE ? OR LOWER(w.english) LIKE ?)")
        params.extend([f"%{search.lower()}%", f"%{search.lower()}%"])

    if pos_filter != "All":
        conditions.append("w.part_of_speech = ?")
        params.append(pos_filter)

    if status_filter == "New":
        conditions.append("up.id IS NULL")
    elif status_filter == "Learning":
        conditions.append("up.status = 'learning' AND up.repetitions < 3")
    elif status_filter == "Learned":
        conditions.append("up.status = 'learning' AND up.repetitions >= 3")

    where_clause = " AND ".join(conditions) if conditions else "1=1"

    # Count query
    count_sql = f"""
        SELECT COUNT(*)
        FROM words w
        LEFT JOIN user_progress up ON w.id = up.word_id AND up.user_id = ?
        WHERE {where_clause}
    """
    total = con.execute(count_sql, params).fetchone()[0]

    # Data query
    data_sql = f"""
        SELECT w.id, w.dutch, w.english, w.part_of_speech, w.article,
               w.frequency_rank, w.example_nl, w.example_en,
               COALESCE(up.repetitions, 0) as repetitions,
               COALESCE(up.easiness_factor, 2.5) as easiness_factor,
               up.next_review_date,
               CASE
                   WHEN up.id IS NULL THEN 'New'
                   WHEN up.repetitions >= 3 THEN 'Learned'
                   ELSE 'Learning'
               END as status
        FROM words w
        LEFT JOIN user_progress up ON w.id = up.word_id AND up.user_id = ?
        WHERE {where_clause}
        ORDER BY w.frequency_rank
        LIMIT {ITEMS_PER_PAGE} OFFSET {offset}
    """
    rows = con.execute(data_sql, params).fetchall()

    columns = [
        "id",
        "dutch",
        "english",
        "part_of_speech",
        "article",
        "frequency_rank",
        "example_nl",
        "example_en",
        "repetitions",
        "easiness_factor",
        "next_review_date",
        "status",
    ]
    return [dict(zip(columns, row)) for row in rows], total


def get_pos_options(con) -> list[str]:
    """Get distinct parts of speech from the database."""
    rows = con.execute(
        "SELECT DISTINCT part_of_speech FROM words WHERE part_of_speech != '' ORDER BY part_of_speech"
    ).fetchall()
    return ["All"] + [r[0] for r in rows]


# ---------------------------------------------------------------------------
# Rendering
# ---------------------------------------------------------------------------
def render():
    """Render the word list page."""
    con = get_connection()
    user_id = st.session_state.user_id

    st.markdown(
        """
        <h1 style="color: #1E3A5F; margin-bottom: 0;">Word List</h1>
        <p style="color: #6B7280; margin-top: 0.25rem;">Browse and filter all 2000 Dutch words</p>
        """,
        unsafe_allow_html=True,
    )

    # Initialize page state
    if "words_page" not in st.session_state:
        st.session_state.words_page = 1

    # Filters row
    filter_col1, filter_col2, filter_col3 = st.columns([2, 1, 1])

    with filter_col1:
        search = st.text_input(
            "Search",
            placeholder="Search Dutch or English...",
            label_visibility="collapsed",
        )

    with filter_col2:
        pos_options = get_pos_options(con)
        pos_filter = st.selectbox(
            "Part of Speech", pos_options, label_visibility="collapsed"
        )

    with filter_col3:
        status_filter = st.selectbox(
            "Status",
            ["All", "New", "Learning", "Learned"],
            label_visibility="collapsed",
        )

    # Reset page when filters change
    filter_key = f"{search}_{pos_filter}_{status_filter}"
    if (
        "last_filter_key" not in st.session_state
        or st.session_state.last_filter_key != filter_key
    ):
        st.session_state.words_page = 1
        st.session_state.last_filter_key = filter_key

    # Fetch data
    words, total_count = fetch_words(
        con, user_id, search, pos_filter, status_filter, st.session_state.words_page
    )
    total_pages = max(1, (total_count + ITEMS_PER_PAGE - 1) // ITEMS_PER_PAGE)

    # Summary
    st.markdown(
        f'<p style="color: #6B7280; font-size: 0.9rem;">'
        f"Showing {len(words)} of {total_count} words (page {st.session_state.words_page}/{total_pages})"
        f"</p>",
        unsafe_allow_html=True,
    )

    if not words:
        st.info("No words match your filters.")
        return

    # Word table using styled HTML for better control
    status_colors = {"New": "#3B82F6", "Learning": "#F59E0B", "Learned": "#10B981"}

    # Table header
    st.markdown(
        """
        <div style="display: grid; grid-template-columns: 60px 1fr 1fr 100px 80px 80px;
                    padding: 0.75rem 1rem; background: #F9FAFB; border-radius: 8px 8px 0 0;
                    font-weight: 600; color: #6B7280; font-size: 0.8rem; text-transform: uppercase;
                    letter-spacing: 0.05em;">
            <span>#</span>
            <span>Dutch</span>
            <span>English</span>
            <span>Type</span>
            <span>Status</span>
            <span>EF</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Table rows
    for word in words:
        display_dutch = (
            f"{word['article']} {word['dutch']}".strip()
            if word.get("article")
            else word["dutch"]
        )
        status = word["status"]
        color = status_colors.get(status, "#6B7280")
        ef = round(word["easiness_factor"], 2) if word["easiness_factor"] else "—"

        st.markdown(
            f"""
            <div style="display: grid; grid-template-columns: 60px 1fr 1fr 100px 80px 80px;
                        padding: 0.6rem 1rem; border-bottom: 1px solid #F3F4F6;
                        font-size: 0.9rem; align-items: center;">
                <span style="color: #9CA3AF;">{word["frequency_rank"]}</span>
                <span style="color: #1E3A5F; font-weight: 600;">{display_dutch}</span>
                <span style="color: #4B5563;">{word["english"]}</span>
                <span style="color: #6B7280; font-size: 0.8rem;">{word.get("part_of_speech", "")}</span>
                <span style="color: {color}; font-weight: 600; font-size: 0.8rem;">{status}</span>
                <span style="color: #6B7280; font-size: 0.8rem;">{ef}</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # Pagination
    st.markdown("<br>", unsafe_allow_html=True)

    if total_pages > 1:
        pg_col1, pg_col2, pg_col3 = st.columns([1, 2, 1])

        with pg_col1:
            if st.button(
                "Previous",
                disabled=st.session_state.words_page <= 1,
                use_container_width=True,
            ):
                st.session_state.words_page -= 1
                st.rerun()

        with pg_col2:
            st.markdown(
                f'<p style="text-align: center; color: #6B7280; padding-top: 0.5rem;">'
                f"Page {st.session_state.words_page} of {total_pages}"
                f"</p>",
                unsafe_allow_html=True,
            )

        with pg_col3:
            if st.button(
                "Next",
                disabled=st.session_state.words_page >= total_pages,
                use_container_width=True,
            ):
                st.session_state.words_page += 1
                st.rerun()

    # Word detail expander (clicking on a word shows details)
    st.markdown("<br>", unsafe_allow_html=True)
    st.subheader("Word Details")
    st.markdown(
        '<p style="color: #6B7280; font-size: 0.85rem;">Select a word to see its full details.</p>',
        unsafe_allow_html=True,
    )

    selected_word = st.selectbox(
        "Select word",
        options=[w["dutch"] for w in words],
        label_visibility="collapsed",
    )

    if selected_word:
        word = next((w for w in words if w["dutch"] == selected_word), None)
        if word:
            detail_col1, detail_col2 = st.columns(2)
            with detail_col1:
                display = (
                    f"{word['article']} {word['dutch']}".strip()
                    if word.get("article")
                    else word["dutch"]
                )
                st.markdown(
                    f"""
                    <div style="background: #FFF8F2; border: 1px solid #FFE0C2;
                                border-radius: 12px; padding: 1.5rem;">
                        <div style="font-size: 1.8rem; font-weight: 700; color: #FF6B00;">
                            {display}
                        </div>
                        <div style="font-size: 1.2rem; color: #1E3A5F; margin-top: 0.25rem;">
                            {word["english"]}
                        </div>
                        <div style="color: #6B7280; margin-top: 0.5rem;">
                            {word.get("part_of_speech", "")} &middot; Rank #{word["frequency_rank"]}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            with detail_col2:
                st.markdown(
                    f"""
                    <div style="background: white; border: 1px solid #E5E7EB;
                                border-radius: 12px; padding: 1.5rem;">
                        <div style="font-weight: 600; color: #1E3A5F; margin-bottom: 0.5rem;">Examples</div>
                        <div style="color: #4B5563; font-style: italic;">
                            {word.get("example_nl", "—")}<br>
                            {word.get("example_en", "—")}
                        </div>
                        <div style="margin-top: 1rem; font-weight: 600; color: #1E3A5F;">Progress</div>
                        <div style="color: #4B5563;">
                            Status: <span style="color: {status_colors.get(word["status"], "#6B7280")}; font-weight: 600;">{word["status"]}</span><br>
                            Repetitions: {word["repetitions"]}<br>
                            Easiness: {round(word["easiness_factor"], 2) if word["easiness_factor"] else "—"}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
