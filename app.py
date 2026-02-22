"""
Woordjes — Dutch Flashcard App (Streamlit Edition)

Main entry point. Handles authentication gate, database initialization,
and page navigation.
"""

import streamlit as st

from core.database import get_connection, init_schema
from core.seeder import seed_words
from core.auth import hash_password, verify_password


# ---------------------------------------------------------------------------
# Database initialization (cached so it only runs once per process)
# ---------------------------------------------------------------------------
@st.cache_resource
def init_db():
    """Initialize database connection, schema, and seed data."""
    con = get_connection()
    init_schema(con)
    seed_words(con)
    return con


# ---------------------------------------------------------------------------
# Session state defaults
# ---------------------------------------------------------------------------
def init_session_state():
    defaults = {
        "authenticated": False,
        "user_id": None,
        "username": None,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


# ---------------------------------------------------------------------------
# Auth UI
# ---------------------------------------------------------------------------
def login_page():
    """Render the login / register page."""
    st.markdown(
        """
        <div style="text-align: center; padding: 2rem 0;">
            <h1 style="color: #FF6B00; font-size: 3rem; margin-bottom: 0;">Woordjes</h1>
            <p style="color: #1E3A5F; font-size: 1.1rem; margin-top: 0.5rem;">
                Master the 2000 most common Dutch words
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    con = init_db()
    tab_login, tab_register = st.tabs(["Login", "Register"])

    with tab_login:
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Login", use_container_width=True)

            if submitted:
                if not username or not password:
                    st.error("Please fill in all fields.")
                else:
                    row = con.execute(
                        "SELECT id, username, password_hash FROM users WHERE username = ?",
                        [username],
                    ).fetchone()
                    if row and verify_password(password, row[2]):
                        st.session_state.authenticated = True
                        st.session_state.user_id = row[0]
                        st.session_state.username = row[1]
                        st.rerun()
                    else:
                        st.error("Invalid username or password.")

    with tab_register:
        with st.form("register_form"):
            new_username = st.text_input("Choose a username")
            new_password = st.text_input("Choose a password", type="password")
            confirm_password = st.text_input("Confirm password", type="password")
            submitted = st.form_submit_button("Register", use_container_width=True)

            if submitted:
                if not new_username or not new_password:
                    st.error("Please fill in all fields.")
                elif len(new_username) < 3:
                    st.error("Username must be at least 3 characters.")
                elif len(new_password) < 6:
                    st.error("Password must be at least 6 characters.")
                elif new_password != confirm_password:
                    st.error("Passwords do not match.")
                else:
                    existing = con.execute(
                        "SELECT id FROM users WHERE username = ?", [new_username]
                    ).fetchone()
                    if existing:
                        st.error("Username already taken.")
                    else:
                        hashed = hash_password(new_password)
                        con.execute(
                            "INSERT INTO users (username, password_hash) VALUES (?, ?)",
                            [new_username, hashed],
                        )
                        row = con.execute(
                            "SELECT id, username FROM users WHERE username = ?",
                            [new_username],
                        ).fetchone()
                        st.session_state.authenticated = True
                        st.session_state.user_id = row[0]
                        st.session_state.username = row[1]
                        st.rerun()


# ---------------------------------------------------------------------------
# Page definitions
# ---------------------------------------------------------------------------
def dashboard_page():
    from pages.dashboard import render

    render()


def study_page():
    from pages.study import render

    render()


def words_page():
    from pages.words import render

    render()


# ---------------------------------------------------------------------------
# Custom CSS
# ---------------------------------------------------------------------------
def inject_custom_css():
    st.markdown(
        """
        <style>
        /* Global font and colors */
        .stApp {
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
        }

        /* Primary button styling */
        .stButton > button[kind="primary"],
        .stFormSubmitButton > button {
            background-color: #FF6B00;
            color: white;
            border: none;
            border-radius: 8px;
            padding: 0.5rem 1.5rem;
            font-weight: 600;
        }
        .stFormSubmitButton > button:hover {
            background-color: #E55E00;
        }

        /* Metric cards */
        [data-testid="stMetric"] {
            background-color: #FFF8F2;
            border: 1px solid #FFE0C2;
            border-radius: 12px;
            padding: 1rem;
        }
        [data-testid="stMetricValue"] {
            color: #1E3A5F;
            font-weight: 700;
        }
        [data-testid="stMetricLabel"] {
            color: #FF6B00;
            font-weight: 600;
            text-transform: uppercase;
            font-size: 0.75rem;
            letter-spacing: 0.05em;
        }

        /* Tabs */
        .stTabs [data-baseweb="tab"] {
            font-weight: 600;
        }
        .stTabs [aria-selected="true"] {
            color: #FF6B00;
        }

        /* Sidebar logout button */
        .sidebar-logout button {
            width: 100%;
            background-color: transparent;
            border: 1px solid #FF6B00;
            color: #FF6B00;
            border-radius: 8px;
        }

        /* Data table styling */
        .stDataFrame {
            border-radius: 12px;
            overflow: hidden;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main():
    st.set_page_config(
        page_title="Woordjes — Learn Dutch",
        page_icon="🇳🇱",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    inject_custom_css()
    init_session_state()

    if not st.session_state.authenticated:
        login_page()
        return

    # Sidebar with user info and logout
    with st.sidebar:
        st.markdown(
            f"""
            <div style="text-align: center; padding: 1rem 0;">
                <h2 style="color: #FF6B00; margin-bottom: 0;">Woordjes</h2>
                <p style="color: #1E3A5F; font-size: 0.9rem;">
                    Welcome, <strong>{st.session_state.username}</strong>
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.divider()

    # Navigation
    dashboard_pg = st.Page(dashboard_page, title="Dashboard", icon="📊", default=True)
    study_pg = st.Page(study_page, title="Study", icon="🎴")
    words_pg = st.Page(words_page, title="Word List", icon="📖")

    nav = st.navigation([dashboard_pg, study_pg, words_pg])

    # Logout in sidebar (after navigation renders)
    with st.sidebar:
        st.divider()
        if st.button("Logout", use_container_width=True, type="secondary"):
            st.session_state.authenticated = False
            st.session_state.user_id = None
            st.session_state.username = None
            st.rerun()

    nav.run()


if __name__ == "__main__":
    main()
else:
    main()
