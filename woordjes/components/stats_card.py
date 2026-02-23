"""Stats card component — reusable metric display card."""

import reflex as rx


def stats_card(
    label: str, value, icon: str = "", color: str = "#FF6B00"
) -> rx.Component:
    """Render a statistics card with label, value, and optional icon."""
    return rx.box(
        rx.vstack(
            rx.text(
                label,
                font_size="0.85em",
                color="gray",
                font_weight="500",
            ),
            rx.heading(
                value,
                size="6",
                color=color,
                font_weight="bold",
            ),
            spacing="1",
            align="start",
        ),
        padding="5",
        border_radius="12px",
        background="white",
        box_shadow="0 1px 3px rgba(0,0,0,0.08)",
        border=f"1px solid {rx.color('gray', 4)}",
        width="100%",
    )
