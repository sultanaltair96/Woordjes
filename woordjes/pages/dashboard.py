"""Dashboard page — statistics overview, charts, and quick actions."""

import reflex as rx

from woordjes.state.auth_state import AuthState
from woordjes.state.dashboard_state import DashboardState
from woordjes.components.navbar import navbar
from woordjes.components.stats_card import stats_card


@rx.page(route="/", on_load=[AuthState.check_auth, DashboardState.load_stats])
def dashboard_page() -> rx.Component:
    """Render the dashboard with stats, charts, and quick actions."""
    return rx.box(
        navbar(),
        rx.box(
            rx.vstack(
                # Header
                rx.hstack(
                    rx.vstack(
                        rx.heading("Dashboard", size="7", color="#1E3A5F"),
                        rx.text(
                            "Your Dutch learning progress at a glance",
                            color="gray",
                            font_size="0.95em",
                        ),
                        spacing="1",
                    ),
                    rx.spacer(),
                    rx.link(
                        rx.button(
                            "Start Studying",
                            background="#FF6B00",
                            color="white",
                            size="3",
                            _hover={"background": "#E55A00"},
                        ),
                        href="/study",
                    ),
                    width="100%",
                    align="center",
                ),
                # Stats cards row
                rx.grid(
                    stats_card(
                        "Words Learned", DashboardState.words_learned, color="#4CAF50"
                    ),
                    stats_card("Due Today", DashboardState.due_today, color="#FF6B00"),
                    stats_card(
                        "Current Streak", DashboardState.current_streak, color="#1E3A5F"
                    ),
                    stats_card(
                        "Accuracy",
                        rx.cond(
                            DashboardState.avg_accuracy > 0,
                            DashboardState.avg_accuracy.to(str) + "%",
                            "N/A",
                        ),
                        color="#9C27B0",
                    ),
                    columns=rx.breakpoints(initial="2", md="4"),
                    spacing="4",
                    width="100%",
                ),
                # Charts row
                rx.grid(
                    # Weekly activity chart
                    rx.box(
                        rx.vstack(
                            rx.heading("Weekly Activity", size="4", color="#1E3A5F"),
                            rx.recharts.bar_chart(
                                rx.recharts.bar(
                                    data_key="reviews",
                                    fill="#FF6B00",
                                ),
                                rx.recharts.x_axis(data_key="day"),
                                rx.recharts.y_axis(),
                                rx.recharts.cartesian_grid(stroke_dasharray="3 3"),
                                rx.recharts.graphing_tooltip(),
                                data=DashboardState.weekly_data,
                                width="100%",
                                height=250,
                            ),
                            spacing="3",
                            width="100%",
                        ),
                        padding="5",
                        border_radius="12px",
                        background="white",
                        box_shadow="0 1px 3px rgba(0,0,0,0.08)",
                        border=f"1px solid {rx.color('gray', 4)}",
                        width="100%",
                    ),
                    # Word mastery distribution
                    rx.box(
                        rx.vstack(
                            rx.heading("Word Mastery", size="4", color="#1E3A5F"),
                            rx.recharts.pie_chart(
                                rx.recharts.pie(
                                    data=[
                                        {
                                            "name": "Learned",
                                            "value": DashboardState.words_learned,
                                            "fill": "#4CAF50",
                                        },
                                        {
                                            "name": "Learning",
                                            "value": DashboardState.words_learning,
                                            "fill": "#FF9800",
                                        },
                                        {
                                            "name": "New",
                                            "value": DashboardState.words_new,
                                            "fill": "#E0E0E0",
                                        },
                                    ],
                                    data_key="value",
                                    name_key="name",
                                    fill="#8884d8",
                                    label=True,
                                ),
                                rx.recharts.graphing_tooltip(),
                                width="100%",
                                height=250,
                            ),
                            spacing="3",
                            width="100%",
                        ),
                        padding="5",
                        border_radius="12px",
                        background="white",
                        box_shadow="0 1px 3px rgba(0,0,0,0.08)",
                        border=f"1px solid {rx.color('gray', 4)}",
                        width="100%",
                    ),
                    columns=rx.breakpoints(initial="1", md="2"),
                    spacing="4",
                    width="100%",
                ),
                # Additional stats row
                rx.grid(
                    stats_card("Total Words", DashboardState.total_words),
                    stats_card(
                        "Learning", DashboardState.words_learning, color="#FF9800"
                    ),
                    stats_card("New Words", DashboardState.words_new, color="gray"),
                    stats_card(
                        "Total Reviews", DashboardState.total_reviews, color="#1E3A5F"
                    ),
                    columns=rx.breakpoints(initial="2", md="4"),
                    spacing="4",
                    width="100%",
                ),
                # Quick actions
                rx.box(
                    rx.vstack(
                        rx.heading("Quick Actions", size="4", color="#1E3A5F"),
                        rx.hstack(
                            rx.link(
                                rx.button(
                                    "Learn New Words",
                                    variant="outline",
                                    color="#FF6B00",
                                    border_color="#FF6B00",
                                ),
                                href="/study",
                            ),
                            rx.link(
                                rx.button(
                                    "Review Due Cards",
                                    variant="outline",
                                    color="#1E3A5F",
                                    border_color="#1E3A5F",
                                ),
                                href="/study",
                            ),
                            rx.link(
                                rx.button(
                                    "Browse All Words",
                                    variant="outline",
                                    color="gray",
                                    border_color="gray",
                                ),
                                href="/words",
                            ),
                            spacing="3",
                            flex_wrap="wrap",
                        ),
                        spacing="3",
                    ),
                    padding="5",
                    border_radius="12px",
                    background="white",
                    box_shadow="0 1px 3px rgba(0,0,0,0.08)",
                    border=f"1px solid {rx.color('gray', 4)}",
                    width="100%",
                ),
                spacing="6",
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
