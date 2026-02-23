"""Authentication state for user login, registration, and session management."""

from typing import Optional

import reflex as rx

from woordjes.core.auth import hash_password, verify_password
from woordjes.core.database import get_connection, init_schema
from woordjes.core.seeder import seed_words


class AuthState(rx.State):
    """Base authentication state shared across all pages."""

    # Session state
    user_id: int = 0
    username: str = ""
    is_authenticated: bool = False

    # Form state
    login_username: str = ""
    login_password: str = ""
    register_username: str = ""
    register_password: str = ""
    register_confirm: str = ""

    # UI feedback
    error_message: str = ""
    success_message: str = ""

    def _init_db(self) -> None:
        """Initialize the database schema and seed words on first access."""
        con = get_connection()
        init_schema(con)
        seed_words(con)

    @rx.event
    def check_auth(self):
        """Redirect to login if not authenticated. Used as on_load handler."""
        self._init_db()
        if not self.is_authenticated:
            return rx.redirect("/login")

    @rx.event
    def handle_login(self, form_data: dict):
        """Process login form submission."""
        self.error_message = ""
        self.success_message = ""

        username = form_data.get("username", "").strip()
        password = form_data.get("password", "")

        if not username or not password:
            self.error_message = "Please fill in all fields."
            return

        con = get_connection()
        result = con.execute(
            "SELECT id, password_hash FROM users WHERE username = ?",
            [username],
        ).fetchone()

        if result is None or not verify_password(password, result[1]):
            self.error_message = "Invalid username or password."
            return

        self.user_id = result[0]
        self.username = username
        self.is_authenticated = True
        self.login_username = ""
        self.login_password = ""
        self.error_message = ""
        return rx.redirect("/")

    @rx.event
    def handle_register(self, form_data: dict):
        """Process registration form submission."""
        self.error_message = ""
        self.success_message = ""

        username = form_data.get("username", "").strip()
        password = form_data.get("password", "")
        confirm = form_data.get("confirm_password", "")

        if not username or not password:
            self.error_message = "Please fill in all fields."
            return

        if len(username) < 3:
            self.error_message = "Username must be at least 3 characters."
            return

        if len(password) < 6:
            self.error_message = "Password must be at least 6 characters."
            return

        if password != confirm:
            self.error_message = "Passwords do not match."
            return

        con = get_connection()
        existing = con.execute(
            "SELECT id FROM users WHERE username = ?", [username]
        ).fetchone()

        if existing is not None:
            self.error_message = "Username already taken."
            return

        pw_hash = hash_password(password)
        con.execute(
            "INSERT INTO users (username, password_hash) VALUES (?, ?)",
            [username, pw_hash],
        )
        row = con.execute(
            "SELECT id FROM users WHERE username = ?", [username]
        ).fetchone()

        self.user_id = row[0]
        self.username = username
        self.is_authenticated = True
        self.register_username = ""
        self.register_password = ""
        self.register_confirm = ""
        self.error_message = ""
        return rx.redirect("/")

    @rx.event
    def logout(self):
        """Clear session and redirect to login."""
        self.user_id = 0
        self.username = ""
        self.is_authenticated = False
        self.error_message = ""
        self.success_message = ""
        return rx.redirect("/login")
