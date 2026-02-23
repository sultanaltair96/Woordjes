"""Application configuration loaded from environment variables."""

import os
from pathlib import Path


# Base paths — in Reflex the project root contains rxconfig.py
BASE_DIR = Path(__file__).resolve().parent.parent.parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "flashcards.duckdb"
SEED_CSV_PATH = DATA_DIR / "dutch_words.csv"

# Auth settings
SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key-change-in-production")

# DuckDB settings
DUCKDB_MEMORY_LIMIT = os.getenv("DUCKDB_MEMORY_LIMIT", "2GB")
DUCKDB_THREADS = int(os.getenv("DUCKDB_THREADS", "4"))
