"""Words page — browse, search, and filter all Dutch words."""

import reflex as rx

from woordjes.state.auth_state import AuthState
from woordjes.state.words_state import WordsState
from woordjes.components.navbar import navbar


def status_badge(status: str) -> rx.Component:
    """Render a colored badge based on word status."""
    color_scheme = {
        "new": "gray",
        "learning": "orange",
        "learned": "green",
    }.get(status, "gray")

    return rx.badge(status.capitalize(), color_scheme=color_scheme, variant="subtle")


def word_row(word: dict) -> rx.Component:
    """Render a single word row in the table."""
    return rx.table.row(
        rx.table.cell(word["frequency"]),
        rx.table.cell(
            rx.hstack(
                rx.cond(
                    word["article"] != "",
                    rx.badge(word["article"], color_scheme="orange", variant="outline"),
                ),
                rx.text(word["dutch"], font_weight="medium"),
                spacing="2",
            )
        ),
        rx.table.cell(word["english"]),
        rx.table.cell(
            rx.cond(word["pos"] != "", word["pos"], "-")
        ),
        rx.table.cell(status_badge(word["status"])),
        rx.table.cell(
            rx.text(
                f"{word['times_seen']}",
                color=rx.cond(word["times_seen"] > 0, "green", "gray"),
            )
        ),
        rx.table.cell(
            rx.text(f"{word['ef']}", color="gray", font_size="0.85em"),
        ),
        rx.table.cell(
            rx.button(
                rx.icon("eye"),
                size="1",
                variant="ghost",
                on_click=WordsState.show_word_detail(word["id"]),
            )
        ),
        _hover={"background": "rgba(0,0,0,0.02)"},
        cursor="pointer",
    )


def pagination_controls() -> rx.Component:
    """Render pagination buttons and info."""
    return rx.hstack(
        rx.button(
            "Previous",
            on_click=WordsState.prev_page,
            disabled=WordsState.page == 1,
            variant="outline",
            size="2",
        ),
        rx.text(
            WordsState.page_info,
            color="gray",
            font_size="0.9em",
            padding_x="3",
        ),
        rx.button(
            "Next",
            on_click=WordsState.next_page,
            disabled=WordsState.page == WordsState.total_pages,
            variant="outline",
            size="2",
        ),
        spacing="3",
        justify="center",
        width="100%",
        padding_y="3",
    )


def word_detail_modal() -> rx.Component:
    """Render the word detail modal."""
    return rx.dialog.root(
        rx.dialog.trigger(),
        rx.dialog.content(
            rx.dialog.title(
                rx.hstack(
                    rx.cond(
                        WordsState.selected_word.get("article", "") != "",
                        rx.badge(
                            WordsState.selected_word.get("article", ""),
                            color_scheme="orange",
                        ),
                    ),
                    rx.text(WordsState.selected_word.get("dutch", "")),
                    spacing="2",
                )
            ),
            rx.dialog.description(
                rx.vstack(
                    # English translation
                    rx.text(
                        WordsState.selected_word.get("english", ""),
                        font_size="1.2em",
                        color="#1E3A5F",
                        font_weight="medium",
                    ),
                    # Example sentences
                    rx.cond(
                        WordsState.selected_word.get("example_nl", "") != "",
                        rx.box(
                            rx.text("Dutch:", font_weight="bold", font_size="0.85em", color="gray"),
                            rx.text(
                                WordsState.selected_word.get("example_nl", ""),
                                font_style="italic",
                                font_size="0.95em",
                            ),
                            spacing="1",
                            width="100%",
                            padding="3",
                            background="rgba(0,0,0,0.02)",
                            border_radius="8px",
                        ),
                    ),
                    rx.cond(
                        WordsState.selected_word.get("example_en", "") != "",
                        rx.box(
                            rx.text("English:", font_weight="bold", font_size="0.85em", color="gray"),
                            rx.text(
                                WordsState.selected_word.get("example_en", ""),
                                font_style="italic",
                                font_size="0.95em",
                            ),
                            spacing="1",
                            width="100%",
                            padding="3",
                            background="rgba(0,0,0,0.02)",
                            border_radius="8px",
                        ),
                    ),
                    # Stats grid
                    rx.grid(
                        rx.box(
                            rx.text("Status", font_size="0.8em", color="gray"),
                            rx.text(
                                WordsState.selected_word.get("status", "new").capitalize(),
                                font_weight="bold",
                            ),
                        ),
                        rx.box(
                            rx.text("Times Seen", font_size="0.8em", color="gray"),
                            rx.text(
                                str(WordsState.selected_word.get("times_seen", 0)),
                                font_weight="bold",
                            ),
                        ),
                        rx.box(
                            rx.text("Times Correct", font_size="0.8em", color="gray"),
                            rx.text(
                                str(WordsState.selected_word.get("times_correct", 0)),
                                font_weight="bold",
                            ),
                        ),
                        rx.box(
                            rx.text("Interval", font_size="0.8em", color="gray"),
                            rx.text(
                                f"{WordsState.selected_word.get('interval', 0)} days",
                                font_weight="bold",
                            ),
                        ),
                        columns="2",
                        spacing="3",
                        width="100%",
                        padding_y="3",
                    ),
                    spacing="4",
                    width="100%",
                )
            ),
            rx.dialog.close(
                rx.button(
                    "Close",
                    on_click=WordsState.close_detail,
                    width="100%",
                    margin_top="4",
                ),
            ),
            width="500px",
        ),
        open=WordsState.show_detail,
    )


def filters_bar() -> rx.Component:
    return rx.hstack(
        rx.box(
            rx.input(
                placeholder="Search words...",
                value=WordsState.search_query,
                on_change=WordsState.set_search,
                width="300px",
            ),
            rx.select.root(
                rx.select.trigger(placeholder="Part of Speech"),
                rx.select.content(
                    rx.select.item("All", value="all", on_click=WordsState.set_pos_filter("all")),
                    rx.select.item("Noun", value="noun", on_click=WordsState.set_pos_filter("noun")),
                    rx.select.item("Verb", value="verb", on_click=WordsState.set_pos_filter("verb")),
                    rx.select.item("Adjective", value="adj", on_click=WordsState.set_pos_filter("adj")),
                    rx.select.item("Adverb", value="adv", on_click=WordsState.set_pos_filter("adv")),
                    rx.select.item("Preposition", value="prep", on_click=WordsState.set_pos_filter("prep")),
                    rx.select.item("Conjunction", value="conj", on_click=WordsState.set_pos_filter("conj")),
                    rx.select.item("Pronoun", value="pron", on_click=WordsState.set_pos_filter("pron")),
                    rx.select.item("Article", value="art", on_click=WordsState.set_pos_filter("art")),
                ),
                value=WordsState.pos_filter,
                on_value_change=WordsState.set_pos_filter,
                width="180px",
            ),
            rx.select.root(
                rx.select.trigger(placeholder="Status"),
                rx.select.content(
                    rx.select.item("All", value="all", on_click=WordsState.set_status_filter("all")),
                    rx.select.item("New", value="new", on_click=WordsState.set_status_filter("new")),
                    rx.select.item("Learning", value="learning", on_click=WordsState.set_status_filter("learning")),
                    rx.select.item("Learned", value="learned", on_click=WordsState.set_status_filter("learned")),
                ),
                value=WordsState.status_filter,
                on_value_change=WordsState.set_status_filter,
                width="150px",
            ),
            rx.spacer(),
            rx.text(
                f"{WordsState.total_words_count} words",
                color="gray",
                font_size="0.9em",
            ),
            spacing="3",
            flex_wrap="wrap",
            width="100%",
        ),
        padding="4",
        background="white",
        border_radius="12px",
        box_shadow="0 1px 3px rgba(0,0,0,0.08)",
        border=f"1px solid {rx.color('gray', 4)}",
    )


@rx.page(route="/words", on_load=[AuthState.check_auth, WordsState.load_words])
def words_page() -> rx.Component:
    """Render the words browser page."""
    return rx.box(
        navbar(),
        word_detail_modal(),
        rx.box(
            rx.vstack(
                # Header
                rx.hstack(
                    rx.vstack(
                        rx.heading("Word List", size="7", color="#1E3A5F"),
                        rx.text(
                            "Browse and search all Dutch words",
                            color="gray",
                            font_size="0.95em",
                        ),
                        spacing="1",
                    ),
                    width="100%",
                ),
                # Filters
                filters_bar(),
                # Words table
                rx.box(
                    rx.table.root(
                        rx.table.header(
                            rx.table.row(
                                rx.table.column_header_cell("#"),
                                rx.table.column_header_cell("Dutch"),
                                rx.table.column_header_cell("English"),
                                rx.table.column_header_cell("Type"),
                                rx.table.column_header_cell("Status"),
                                rx.table.column_header_cell("Seen"),
                                rx.table.column_header_cell("EF"),
                                rx.table.column_header_cell(""),
                            ),
                        ),
                        rx.table.body(
                            rx.foreach(WordsState.words_list, word_row),
                        ),
                    ),
                    background="white",
                    border_radius="12px",
                    box_shadow="0 1px 3px rgba(0,0,0,0.08)",
                    border=f"1px solid {rx.color('gray', 4)}",
                    overflow_x="auto",
                ),
                # Pagination
                pagination_controls(),
                spacing="4",
                width="100%",
                padding_y="6",
            ),
            max_width="1200px",
            margin_x="auto",
            padding_x="6",
        ),
        background="#f5f7fa",
        min_height="100vh",
    )
