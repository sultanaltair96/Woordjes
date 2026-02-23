"""Navbar component — top navigation bar with user menu."""

import reflex as rx

from woordjes.state.auth_state import AuthState


def navbar() -> rx.Component:
    """Render the top navigation bar."""
    return rx.box(
        rx.hstack(
            # Logo / brand
            rx.link(
                rx.hstack(
                    rx.text(
                        "Woordjes",
                        font_size="1.5em",
                        font_weight="bold",
                        color="white",
                    ),
                    rx.text(
                        "NL", color="#FF6B00", font_weight="bold", font_size="0.9em"
                    ),
                    spacing="1",
                    align="center",
                ),
                href="/",
                _hover={"text_decoration": "none"},
            ),
            # Navigation links
            rx.hstack(
                rx.link(
                    rx.text(
                        "Dashboard", color="rgba(255,255,255,0.85)", font_size="0.95em"
                    ),
                    href="/",
                    _hover={"color": "white"},
                ),
                rx.link(
                    rx.text(
                        "Study", color="rgba(255,255,255,0.85)", font_size="0.95em"
                    ),
                    href="/study",
                    _hover={"color": "white"},
                ),
                rx.link(
                    rx.text(
                        "Words", color="rgba(255,255,255,0.85)", font_size="0.95em"
                    ),
                    href="/words",
                    _hover={"color": "white"},
                ),
                spacing="6",
                align="center",
            ),
            # User menu
            rx.hstack(
                rx.text(
                    AuthState.username,
                    color="rgba(255,255,255,0.7)",
                    font_size="0.9em",
                ),
                rx.button(
                    "Logout",
                    on_click=AuthState.logout,
                    variant="ghost",
                    color="white",
                    size="1",
                    _hover={"background": "rgba(255,255,255,0.1)"},
                ),
                spacing="3",
                align="center",
            ),
            justify="between",
            align="center",
            width="100%",
            max_width="1200px",
            margin_x="auto",
            padding_x="6",
        ),
        background="#1E3A5F",
        padding_y="3",
        width="100%",
        position="sticky",
        top="0",
        z_index="50",
        box_shadow="0 2px 8px rgba(0,0,0,0.15)",
    )
