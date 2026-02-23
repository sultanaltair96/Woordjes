"""DuckDB database manager with schema initialization."""

import threading
from typing import Optional

import duckdb

from woordjes.core.config import DB_PATH, DATA_DIR, DUCKDB_MEMORY_LIMIT, DUCKDB_THREADS

# Module-level singleton connection
_connection: Optional[duckdb.DuckDBPyConnection] = None
_lock = threading.Lock()


def get_connection() -> duckdb.DuckDBPyConnection:
    """Get a persistent DuckDB connection, creating the DB if needed."""
    global _connection
    if _connection is not None:
        return _connection
    with _lock:
        if _connection is not None:
            return _connection
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        _connection = duckdb.connect(str(DB_PATH))
        _connection.execute(f"SET memory_limit='{DUCKDB_MEMORY_LIMIT}'")
        _connection.execute(f"SET threads={DUCKDB_THREADS}")
        return _connection


def init_schema(con: duckdb.DuckDBPyConnection) -> None:
    """Create tables, sequences, and indexes if they don't exist."""
    for seq in ["user_id_seq", "progress_id_seq", "review_id_seq"]:
        try:
            con.execute(f"CREATE SEQUENCE IF NOT EXISTS {seq}")
        except duckdb.CatalogException:
            pass

    con.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY DEFAULT nextval('user_id_seq'),
            username VARCHAR UNIQUE NOT NULL,
            password_hash VARCHAR NOT NULL,
            created_at TIMESTAMP DEFAULT current_timestamp,
            daily_new_cards_limit INTEGER DEFAULT 20,
            theme VARCHAR DEFAULT 'light'
        )
    """)

    con.execute("""
        CREATE TABLE IF NOT EXISTS words (
            id INTEGER PRIMARY KEY,
            dutch VARCHAR NOT NULL,
            english VARCHAR NOT NULL,
            example_nl VARCHAR,
            example_en VARCHAR,
            part_of_speech VARCHAR,
            frequency_rank INTEGER NOT NULL,
            article VARCHAR
        )
    """)

    con.execute("""
        CREATE TABLE IF NOT EXISTS user_progress (
            id INTEGER PRIMARY KEY DEFAULT nextval('progress_id_seq'),
            user_id INTEGER NOT NULL REFERENCES users(id),
            word_id INTEGER NOT NULL REFERENCES words(id),
            easiness_factor DOUBLE DEFAULT 2.5,
            interval_days INTEGER DEFAULT 0,
            repetitions INTEGER DEFAULT 0,
            next_review_date TIMESTAMP DEFAULT current_timestamp,
            last_review_date TIMESTAMP,
            status VARCHAR DEFAULT 'new',
            times_seen INTEGER DEFAULT 0,
            times_correct INTEGER DEFAULT 0,
            UNIQUE(user_id, word_id)
        )
    """)

    con.execute("""
        CREATE TABLE IF NOT EXISTS review_history (
            id INTEGER PRIMARY KEY DEFAULT nextval('review_id_seq'),
            user_id INTEGER NOT NULL REFERENCES users(id),
            word_id INTEGER NOT NULL REFERENCES words(id),
            quality INTEGER NOT NULL,
            easiness_factor DOUBLE NOT NULL,
            interval_days INTEGER NOT NULL,
            reviewed_at TIMESTAMP DEFAULT current_timestamp
        )
    """)

    index_definitions = [
        ("idx_progress_user_review", "user_progress", "user_id, next_review_date"),
        ("idx_progress_user_word", "user_progress", "user_id, word_id"),
        ("idx_progress_status", "user_progress", "user_id, status"),
        ("idx_words_frequency", "words", "frequency_rank"),
        ("idx_words_pos", "words", "part_of_speech"),
        ("idx_review_history_user", "review_history", "user_id, reviewed_at"),
    ]
    for name, table, columns in index_definitions:
        try:
            con.execute(f"CREATE INDEX IF NOT EXISTS {name} ON {table} ({columns})")
        except duckdb.CatalogException:
            pass
