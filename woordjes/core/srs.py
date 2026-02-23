"""SM-2 spaced repetition algorithm implementation."""

from math import ceil
from datetime import datetime, timedelta, timezone
from random import uniform
from dataclasses import dataclass

MIN_EASINESS_FACTOR = 1.3
DEFAULT_EASINESS_FACTOR = 2.5
FUZZ_RANGE = 0.05


@dataclass
class ReviewResult:
    easiness_factor: float
    interval_days: int
    repetitions: int
    next_review_date: datetime


def calculate_easiness_factor(current_ef: float, quality: int) -> float:
    new_ef = current_ef + (0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02))
    return max(MIN_EASINESS_FACTOR, new_ef)


def calculate_interval(
    repetitions: int, easiness_factor: float, previous_interval: int
) -> int:
    if repetitions <= 0:
        return 1
    if repetitions == 1:
        return 1
    if repetitions == 2:
        return 6
    return ceil(previous_interval * easiness_factor)


def apply_fuzz(interval: int) -> int:
    if interval < 3:
        return interval
    fuzz = uniform(-FUZZ_RANGE, FUZZ_RANGE)
    return max(1, ceil(interval * (1 + fuzz)))


def map_button_to_quality(button: str) -> int:
    """Maps UI buttons to SM-2 quality ratings.

    Again=1 (complete failure), Hard=2 (incorrect but recognized),
    Good=4 (correct with hesitation), Easy=5 (perfect recall).
    """
    mapping = {"again": 1, "hard": 2, "good": 4, "easy": 5}
    return mapping.get(button.lower(), 4)


def process_review(
    quality: int,
    current_ef: float,
    current_interval: int,
    current_repetitions: int,
) -> ReviewResult:
    if quality >= 3:
        new_repetitions = current_repetitions + 1
        new_ef = calculate_easiness_factor(current_ef, quality)
        raw_interval = calculate_interval(new_repetitions, new_ef, current_interval)
        new_interval = apply_fuzz(raw_interval)
    else:
        new_repetitions = 0
        new_interval = 1
        new_ef = max(MIN_EASINESS_FACTOR, current_ef - 0.2)

    next_review = datetime.now(timezone.utc) + timedelta(days=new_interval)

    return ReviewResult(
        easiness_factor=round(new_ef, 4),
        interval_days=new_interval,
        repetitions=new_repetitions,
        next_review_date=next_review,
    )
