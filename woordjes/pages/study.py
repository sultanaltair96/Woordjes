"""Study page — flashcard study with mode selection, card review, and session summary."""

import reflex as rx

from woordjes.state.auth_state import AuthState
from woordjes.state.study_state import StudyState
from woordjes.components.navbar import navbar


def mode_button(
    mode: str, label: str, description: str, icon_char: str
) -> rx.Component:
    """Render a study mode selection button."""
    return rx.box(
        rx.vstack(
            rx.text(icon_char, font_size="2em"),
            rx.text(label, font_weight="bold", color="#1E3A5F"),
            rx.text(description, font_size="0.8em", color="gray", text_align="center"),
            spacing="2",
            align="center",
        ),
        padding="5",
        border_radius="12px",
        background="white",
        box_shadow="0 1px 3px rgba(0,0,0,0.08)",
        border=rx.cond(
            StudyState.study_mode == mode,
            "2px solid #FF6B00",
            f"1px solid {rx.color('gray', 4)}",
        ),
        cursor="pointer",
        on_click=StudyState.set_mode(mode),
        _hover={"box_shadow": "0 4px 12px rgba(0,0,0,0.12)"},
        width="100%",
    )


def mode_selector() -> rx.Component:
    """Render the study mode selection screen."""
    return rx.vstack(
        rx.heading("Choose Study Mode", size="6", color="#1E3A5F"),
        rx.text("Select how you want to study today", color="gray"),
        rx.grid(
            mode_button("new", "New Words", "Learn words you haven't seen yet", "[N]"),
            mode_button("review", "Review", "Review words that are due today", "[R]"),
            mode_button(
                "difficult", "Difficult", "Focus on words you find challenging", "[D]"
            ),
            mode_button(
                "mixed", "Mixed", "Combination of due reviews and new words", "[M]"
            ),
            columns=rx.breakpoints(initial="1", sm="2", md="4"),
            spacing="4",
            width="100%",
        ),
        rx.button(
            "Start Session",
            on_click=StudyState.start_session,
            background="#FF6B00",
            color="white",
            size="3",
            width="200px",
            _hover={"background": "#E55A00"},
        ),
        spacing="5",
        align="center",
        width="100%",
    )


def flashcard() -> rx.Component:
    """Render the interactive flashcard with flip animation."""
    return rx.box(
        # Card container with flip
        rx.box(
            rx.cond(
                StudyState.is_flipped,
                # Back of card (answer)
                rx.vstack(
                    rx.text(
                        "ANSWER",
                        font_size="0.7em",
                        color="gray",
                        letter_spacing="0.1em",
                    ),
                    rx.heading(
                        StudyState.current_english,
                        size="7",
                        color="#1E3A5F",
                        text_align="center",
                    ),
                    rx.cond(
                        StudyState.current_example_en != "",
                        rx.text(
                            StudyState.current_example_en,
                            color="gray",
                            font_size="0.9em",
                            font_style="italic",
                            text_align="center",
                        ),
                    ),
                    rx.divider(),
                    rx.hstack(
                        rx.cond(
                            StudyState.current_article != "",
                            rx.badge(StudyState.current_article, color_scheme="orange"),
                        ),
                        rx.cond(
                            StudyState.current_pos != "",
                            rx.badge(StudyState.current_pos, color_scheme="blue"),
                        ),
                        rx.badge(
                            rx.text("#", StudyState.current_frequency.to(str)),
                            color_scheme="gray",
                        ),
                        spacing="2",
                        justify="center",
                    ),
                    spacing="4",
                    align="center",
                    justify="center",
                    min_height="250px",
                    padding="8",
                ),
                # Front of card (question)
                rx.vstack(
                    rx.text(
                        "DUTCH", font_size="0.7em", color="gray", letter_spacing="0.1em"
                    ),
                    rx.heading(
                        rx.cond(
                            StudyState.current_article != "",
                            StudyState.current_article + " " + StudyState.current_dutch,
                            StudyState.current_dutch,
                        ),
                        size="7",
                        color="#FF6B00",
                        text_align="center",
                    ),
                    rx.cond(
                        StudyState.current_example_nl != "",
                        rx.text(
                            StudyState.current_example_nl,
                            color="gray",
                            font_size="0.9em",
                            font_style="italic",
                            text_align="center",
                        ),
                    ),
                    # TTS button
                    rx.button(
                        "Listen",
                        on_click=rx.call_script(
                            f"const u = new SpeechSynthesisUtterance('{{}}'.replace(/'/g, \"\\\\'\"));"
                            "u.lang = 'nl-NL'; u.rate = 0.85; speechSynthesis.speak(u);".replace(
                                "'{{}}'",
                                "'"
                                + "' + "
                                + "document.querySelector('[data-dutch-word]')?.getAttribute('data-dutch-word') || ''"
                                + " + '",
                            )
                        ),
                        variant="ghost",
                        color="#1E3A5F",
                        size="1",
                    ),
                    rx.text(
                        "Click card to reveal answer",
                        font_size="0.8em",
                        color="lightgray",
                    ),
                    spacing="4",
                    align="center",
                    justify="center",
                    min_height="250px",
                    padding="8",
                ),
            ),
            on_click=StudyState.flip_card,
            cursor="pointer",
            border_radius="16px",
            background="white",
            box_shadow="0 4px 16px rgba(0,0,0,0.1)",
            width="100%",
            max_width="500px",
            transition="transform 0.3s ease",
            _hover={"transform": "scale(1.02)"},
        ),
        width="100%",
        display="flex",
        justify_content="center",
    )


def review_buttons() -> rx.Component:
    """Render the review quality buttons (Again, Hard, Good, Easy)."""
    return rx.cond(
        StudyState.is_flipped,
        rx.hstack(
            rx.button(
                "Again",
                on_click=StudyState.submit_review("again"),
                color_scheme="red",
                variant="solid",
                size="3",
            ),
            rx.button(
                "Hard",
                on_click=StudyState.submit_review("hard"),
                color_scheme="orange",
                variant="solid",
                size="3",
            ),
            rx.button(
                "Good",
                on_click=StudyState.submit_review("good"),
                color_scheme="green",
                variant="solid",
                size="3",
            ),
            rx.button(
                "Easy",
                on_click=StudyState.submit_review("easy"),
                color_scheme="blue",
                variant="solid",
                size="3",
            ),
            spacing="3",
            justify="center",
            flex_wrap="wrap",
        ),
        rx.text(""),  # Empty placeholder when card is not flipped
    )


def progress_bar() -> rx.Component:
    """Render the session progress indicator."""
    return rx.vstack(
        rx.hstack(
            rx.text(
                f"Card ",
                rx.text(
                    (StudyState.current_index + 1).to(str),
                    as_="span",
                    font_weight="bold",
                ),
                " of ",
                rx.text(
                    StudyState.total_cards.to(str),
                    as_="span",
                    font_weight="bold",
                ),
                font_size="0.9em",
                color="gray",
            ),
            rx.spacer(),
            rx.text(
                StudyState.progress_pct.to(str) + "%",
                font_size="0.9em",
                color="#FF6B00",
                font_weight="bold",
            ),
            width="100%",
        ),
        rx.progress(value=StudyState.progress_pct, width="100%", color_scheme="orange"),
        width="100%",
        max_width="500px",
        spacing="1",
    )


def render_result_row(result: dict) -> rx.Component:
    """Render a single row in the session results table."""
    return rx.table.row(
        rx.table.cell(result["dutch"]),
        rx.table.cell(result["english"]),
        rx.table.cell(
            rx.badge(
                result["quality"],
                color_scheme=rx.cond(result["correct"], "green", "red"),
            )
        ),
    )


def session_summary() -> rx.Component:
    """Render the session completion summary."""
    return rx.vstack(
        rx.heading("Session Complete!", size="6", color="#4CAF50"),
        rx.grid(
            rx.box(
                rx.vstack(
                    rx.text("Cards Studied", color="gray", font_size="0.85em"),
                    rx.heading(StudyState.cards_studied, size="6", color="#1E3A5F"),
                    spacing="1",
                    align="center",
                ),
                padding="4",
                border_radius="12px",
                background="white",
                box_shadow="0 1px 3px rgba(0,0,0,0.08)",
            ),
            rx.box(
                rx.vstack(
                    rx.text("Accuracy", color="gray", font_size="0.85em"),
                    rx.heading(
                        StudyState.accuracy_pct.to(str) + "%",
                        size="6",
                        color=rx.cond(
                            StudyState.accuracy_pct >= 70, "#4CAF50", "#FF6B00"
                        ),
                    ),
                    spacing="1",
                    align="center",
                ),
                padding="4",
                border_radius="12px",
                background="white",
                box_shadow="0 1px 3px rgba(0,0,0,0.08)",
            ),
            columns=rx.breakpoints(initial="2"),
            spacing="4",
            width="100%",
            max_width="400px",
        ),
        # Results table
        rx.cond(
            StudyState.cards_studied > 0,
            rx.box(
                rx.table.root(
                    rx.table.header(
                        rx.table.row(
                            rx.table.column_header_cell("Dutch"),
                            rx.table.column_header_cell("English"),
                            rx.table.column_header_cell("Rating"),
                        ),
                    ),
                    rx.table.body(
                        rx.foreach(StudyState.session_results, render_result_row),
                    ),
                    width="100%",
                ),
                width="100%",
                max_width="500px",
                overflow_x="auto",
            ),
        ),
        rx.hstack(
            rx.button(
                "Study Again",
                on_click=StudyState.end_session,
                background="#FF6B00",
                color="white",
                _hover={"background": "#E55A00"},
            ),
            rx.link(
                rx.button("Back to Dashboard", variant="outline"),
                href="/",
            ),
            spacing="3",
        ),
        spacing="5",
        align="center",
        width="100%",
    )


def study_view() -> rx.Component:
    """Render the active study session (card + buttons)."""
    return rx.vstack(
        progress_bar(),
        flashcard(),
        review_buttons(),
        rx.button(
            "End Session",
            on_click=StudyState.end_session,
            variant="ghost",
            color="gray",
            size="1",
        ),
        spacing="5",
        align="center",
        width="100%",
    )


@rx.page(route="/study", on_load=AuthState.check_auth)
def study_page() -> rx.Component:
    """Render the study page with mode selection, study session, or summary."""
    return rx.box(
        navbar(),
        rx.box(
            rx.vstack(
                rx.cond(
                    StudyState.session_complete,
                    session_summary(),
                    rx.cond(
                        StudyState.session_active,
                        study_view(),
                        mode_selector(),
                    ),
                ),
                spacing="6",
                width="100%",
                padding_y="8",
                align="center",
            ),
            max_width="1200px",
            margin_x="auto",
            padding_x="6",
        ),
        background="#f5f7fa",
        min_height="100vh",
    )
