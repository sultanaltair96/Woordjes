from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    password: str = Field(min_length=6, max_length=128)


class UserLogin(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: int
    username: str


class WordOut(BaseModel):
    id: int
    dutch: str
    english: str
    example_nl: Optional[str] = None
    example_en: Optional[str] = None
    part_of_speech: Optional[str] = None
    frequency_rank: int
    article: Optional[str] = None


class CardOut(BaseModel):
    word: WordOut
    easiness_factor: float
    interval_days: int
    repetitions: int
    status: str
    times_seen: int
    times_correct: int


class ReviewRequest(BaseModel):
    word_id: int
    quality: str = Field(description="One of: again, hard, good, easy")


class ReviewResponse(BaseModel):
    word_id: int
    new_easiness_factor: float
    new_interval_days: int
    new_repetitions: int
    next_review_date: datetime


class StatsResponse(BaseModel):
    total_words: int
    words_learned: int
    words_in_progress: int
    words_new: int
    due_today: int
    due_tomorrow: int
    average_easiness: float
    retention_rate: float
    current_streak: int
    reviews_today: int
    total_reviews: int


class StudySessionRequest(BaseModel):
    mode: str = Field(description="One of: new, review, mixed, difficult")
    limit: int = Field(default=20, ge=1, le=100)
    pos_filter: Optional[str] = None
    freq_min: Optional[int] = None
    freq_max: Optional[int] = None
