"""Login page — authentication and registration forms."""

import reflex as rx

from woordjes.state.auth_state import AuthState
from woordjes.core.database import get_connection, init_schema
from woordjes.core.seeder import seed_words


class LoginPageState(rx.State):
    """Local state for toggling between login and register forms."""

    show_register: bool = False

    @rx.event
    def toggle_form(self):
        """Toggle between login and register views."""
        self.show_register = not self.show_register
        auth = self.get_state(AuthState)
        auth.error_message = ""

    @rx.event
    def init_login_page(self):
        """Initialize database on login page load."""
        con = get_connection()
        init_schema(con)
        seed_words(con)


def login_form() -> rx.Component:
    """Render the login form."""
    return rx.form(
        rx.vstack(
            rx.heading("Welcome Back", size="5", color="#1E3A5F"),
            rx.text(
                "Sign in to continue learning Dutch", color="gray", font_size="0.9em"
            ),
            rx.cond(
                AuthState.error_message != "",
                rx.callout(
                    AuthState.error_message,
                    icon="alert_triangle",
                    color_scheme="red",
                    width="100%",
                ),
            ),
            rx.vstack(
                rx.text("Username", font_weight="500", font_size="0.9em"),
                rx.input(
                    name="username",
                    placeholder="Enter your username",
                    required=True,
                    width="100%",
                ),
                spacing="1",
                width="100%",
            ),
            rx.vstack(
                rx.text("Password", font_weight="500", font_size="0.9em"),
                rx.input(
                    name="password",
                    type="password",
                    placeholder="Enter your password",
                    required=True,
                    width="100%",
                ),
                spacing="1",
                width="100%",
            ),
            rx.button(
                "Sign In",
                type="submit",
                width="100%",
                background="#FF6B00",
                color="white",
                _hover={"background": "#E55A00"},
            ),
            rx.hstack(
                rx.text("Don't have an account?", color="gray", font_size="0.85em"),
                rx.link(
                    "Register",
                    on_click=LoginPageState.toggle_form,
                    color="#FF6B00",
                    font_size="0.85em",
                    cursor="pointer",
                ),
                spacing="2",
            ),
            spacing="4",
            width="100%",
        ),
        on_submit=AuthState.handle_login,
        width="100%",
    )


def register_form() -> rx.Component:
    """Render the registration form."""
    return rx.form(
        rx.vstack(
            rx.heading("Create Account", size="5", color="#1E3A5F"),
            rx.text(
                "Start your Dutch learning journey", color="gray", font_size="0.9em"
            ),
            rx.cond(
                AuthState.error_message != "",
                rx.callout(
                    AuthState.error_message,
                    icon="alert_triangle",
                    color_scheme="red",
                    width="100%",
                ),
            ),
            rx.vstack(
                rx.text("Username", font_weight="500", font_size="0.9em"),
                rx.input(
                    name="username",
                    placeholder="Choose a username (min 3 chars)",
                    required=True,
                    width="100%",
                ),
                spacing="1",
                width="100%",
            ),
            rx.vstack(
                rx.text("Password", font_weight="500", font_size="0.9em"),
                rx.input(
                    name="password",
                    type="password",
                    placeholder="Choose a password (min 6 chars)",
                    required=True,
                    width="100%",
                ),
                spacing="1",
                width="100%",
            ),
            rx.vstack(
                rx.text("Confirm Password", font_weight="500", font_size="0.9em"),
                rx.input(
                    name="confirm_password",
                    type="password",
                    placeholder="Confirm your password",
                    required=True,
                    width="100%",
                ),
                spacing="1",
                width="100%",
            ),
            rx.button(
                "Create Account",
                type="submit",
                width="100%",
                background="#FF6B00",
                color="white",
                _hover={"background": "#E55A00"},
            ),
            rx.hstack(
                rx.text("Already have an account?", color="gray", font_size="0.85em"),
                rx.link(
                    "Sign In",
                    on_click=LoginPageState.toggle_form,
                    color="#FF6B00",
                    font_size="0.85em",
                    cursor="pointer",
                ),
                spacing="2",
            ),
            spacing="4",
            width="100%",
        ),
        on_submit=AuthState.handle_register,
        width="100%",
    )


@rx.page(route="/login", on_load=LoginPageState.init_login_page)
def login_page() -> rx.Component:
    """Render the login/register page."""
    return rx.box(
        rx.center(
            rx.vstack(
                # Logo
                rx.vstack(
                    rx.heading(
                        "Woordjes",
                        size="8",
                        color="#1E3A5F",
                        font_weight="bold",
                    ),
                    rx.text(
                        "Master the 2000 most common Dutch words",
                        color="gray",
                        font_size="1em",
                    ),
                    align="center",
                    spacing="2",
                ),
                # Form card
                rx.card(
                    rx.cond(
                        LoginPageState.show_register,
                        register_form(),
                        login_form(),
                    ),
                    width="100%",
                    max_width="420px",
                    padding="6",
                ),
                spacing="6",
                align="center",
                width="100%",
                max_width="420px",
            ),
            min_height="100vh",
            padding="4",
        ),
        background="linear-gradient(135deg, #f5f7fa 0%, #e4e8ec 100%)",
        min_height="100vh",
    )
