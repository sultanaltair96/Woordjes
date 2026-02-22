"""Dashboard page — learning statistics and quick actions."""

import streamlit as st
import plotly.graph_objects as go
from datetime import datetime, timedelta, timezone

from core.database import get_connection


def get_stats(con, user_id: int) -> dict:
    """Fetch comprehensive learning statistics for the user."""
    now = datetime.now(timezone.utc)
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    tomorrow_end = today_start + timedelta(days=1)

    total_words = con.execute("SELECT COUNT(*) FROM words").fetchone()[0]

    learned = con.execute(
        "SELECT COUNT(*) FROM user_progress WHERE user_id = ? AND status = 'learning' AND repetitions >= 3",
        [user_id],
    ).fetchone()[0]

    in_progress = con.execute(
        "SELECT COUNT(*) FROM user_progress WHERE user_id = ? AND status = 'learning' AND repetitions < 3",
        [user_id],
    ).fetchone()[0]

    words_new = total_words - learned - in_progress

    due_today = con.execute(
        "SELECT COUNT(*) FROM user_progress WHERE user_id = ? AND next_review_date <= ?",
        [user_id, now],
    ).fetchone()[0]

    due_tomorrow = con.execute(
        "SELECT COUNT(*) FROM user_progress WHERE user_id = ? AND next_review_date <= ?",
        [user_id, tomorrow_end],
    ).fetchone()[0]

    avg_ef_row = con.execute(
        "SELECT AVG(easiness_factor) FROM user_progress WHERE user_id = ? AND status = 'learning'",
        [user_id],
    ).fetchone()
    avg_ef = round(avg_ef_row[0], 2) if avg_ef_row[0] else 2.5

    total_seen = (
        con.execute(
            "SELECT SUM(times_seen) FROM user_progress WHERE user_id = ?", [user_id]
        ).fetchone()[0]
        or 0
    )
    total_correct = (
        con.execute(
            "SELECT SUM(times_correct) FROM user_progress WHERE user_id = ?", [user_id]
        ).fetchone()[0]
        or 0
    )
    retention = round(total_correct / total_seen * 100, 1) if total_seen > 0 else 0.0

    reviews_today = con.execute(
        "SELECT COUNT(*) FROM review_history WHERE user_id = ? AND reviewed_at >= ?",
        [user_id, today_start],
    ).fetchone()[0]

    total_reviews = con.execute(
        "SELECT COUNT(*) FROM review_history WHERE user_id = ?", [user_id]
    ).fetchone()[0]

    # Streak calculation
    rows = con.execute(
        """SELECT DISTINCT CAST(reviewed_at AS DATE) as review_date
           FROM review_history WHERE user_id = ?
           ORDER BY review_date DESC LIMIT 365""",
        [user_id],
    ).fetchall()

    streak = 0
    today = now.date()
    for i, (review_date,) in enumerate(rows):
        expected = today - timedelta(days=i)
        if review_date == expected:
            streak += 1
        else:
            break

    # Weekly activity
    week_data = []
    for i in range(6, -1, -1):
        day = today_start - timedelta(days=i)
        day_end = day + timedelta(days=1)
        count = con.execute(
            "SELECT COUNT(*) FROM review_history WHERE user_id = ? AND reviewed_at >= ? AND reviewed_at < ?",
            [user_id, day, day_end],
        ).fetchone()[0]
        week_data.append({"day": day.strftime("%a"), "reviews": count})

    return {
        "total_words": total_words,
        "words_learned": learned,
        "words_in_progress": in_progress,
        "words_new": words_new,
        "due_today": due_today,
        "due_tomorrow": due_tomorrow,
        "average_easiness": avg_ef,
        "retention_rate": retention,
        "current_streak": streak,
        "reviews_today": reviews_today,
        "total_reviews": total_reviews,
        "week_data": week_data,
    }


def render():
    """Render the dashboard page."""
    con = get_connection()
    user_id = st.session_state.user_id
    stats = get_stats(con, user_id)

    st.markdown(
        f"""
        <h1 style="color: #1E3A5F; margin-bottom: 0;">Welcome back, {st.session_state.username}</h1>
        <p style="color: #6B7280; margin-top: 0.25rem;">Keep up the momentum!</p>
        """,
        unsafe_allow_html=True,
    )

    # Progress bar
    learned_pct = (
        min((stats["words_learned"] / stats["total_words"]) * 100, 100)
        if stats["total_words"] > 0
        else 0
    )
    st.markdown(
        f"""
        <div style="display: flex; justify-content: space-between; margin-bottom: 0.25rem;">
            <span style="font-weight: 600; color: #1E3A5F;">Course Progress</span>
            <span style="color: #6B7280;">{stats["words_learned"]} / {stats["total_words"]} words</span>
        </div>
        <div style="background: #E5E7EB; border-radius: 10px; height: 12px; overflow: hidden;">
            <div style="background: linear-gradient(90deg, #FF6B00, #FF8A3D); width: {learned_pct}%; height: 100%; border-radius: 10px; transition: width 0.5s;"></div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("<br>", unsafe_allow_html=True)

    # Stats cards
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Words Learned", stats["words_learned"])
    with col2:
        st.metric("Due Today", stats["due_today"])
    with col3:
        st.metric("Retention Rate", f"{stats['retention_rate']}%")
    with col4:
        st.metric("Streak", f"{stats['current_streak']} days")

    st.markdown("<br>", unsafe_allow_html=True)

    # Two-column layout: chart + activity
    chart_col, activity_col = st.columns([2, 1])

    with chart_col:
        st.subheader("Weekly Activity")
        if stats["week_data"]:
            days = [d["day"] for d in stats["week_data"]]
            reviews = [d["reviews"] for d in stats["week_data"]]
            fig = go.Figure(
                data=[
                    go.Bar(
                        x=days,
                        y=reviews,
                        marker_color="#FF6B00",
                        marker_cornerradius=4,
                    )
                ]
            )
            fig.update_layout(
                plot_bgcolor="white",
                paper_bgcolor="white",
                margin=dict(l=20, r=20, t=20, b=20),
                height=250,
                xaxis=dict(showgrid=False),
                yaxis=dict(showgrid=True, gridcolor="#F3F4F6"),
            )
            st.plotly_chart(fig, use_container_width=True)

    with activity_col:
        st.subheader("Today's Activity")
        st.metric("Reviews Today", stats["reviews_today"])
        st.metric("Total Reviews", stats["total_reviews"])
        st.metric("Avg. Easiness", stats["average_easiness"])

    st.markdown("<br>", unsafe_allow_html=True)

    # Quick actions — set study mode and let user navigate via sidebar
    st.subheader("Quick Actions")
    a1, a2, a3, a4 = st.columns(4)

    with a1:
        if st.button("New Words", use_container_width=True, icon="🆕"):
            st.session_state.study_mode = "new"
            st.session_state.study_cards = None  # reset cards
            st.switch_page("pages/study.py")

    with a2:
        if st.button("Review Due", use_container_width=True, icon="🔄"):
            st.session_state.study_mode = "review"
            st.session_state.study_cards = None
            st.switch_page("pages/study.py")

    with a3:
        if st.button("Mixed Practice", use_container_width=True, icon="🔀"):
            st.session_state.study_mode = "mixed"
            st.session_state.study_cards = None
            st.switch_page("pages/study.py")

    with a4:
        if st.button("Difficult Words", use_container_width=True, icon="💪"):
            st.session_state.study_mode = "difficult"
            st.session_state.study_cards = None
            st.switch_page("pages/study.py")

    # Word distribution
    st.markdown("<br>", unsafe_allow_html=True)
    st.subheader("Word Status")
    dist_col1, dist_col2, dist_col3 = st.columns(3)
    with dist_col1:
        st.metric("New", stats["words_new"])
    with dist_col2:
        st.metric("In Progress", stats["words_in_progress"])
    with dist_col3:
        st.metric("Due Tomorrow", stats["due_tomorrow"])
