from typing import Optional
import duckdb
from anyio import to_thread

from app.core.config import DB_PATH, DATA_DIR, DUCKDB_MEMORY_LIMIT, DUCKDB_THREADS


class DatabaseManager:
    def __init__(self, db_path: str = str(DB_PATH)):
        self.db_path = db_path
        self.con: Optional[duckdb.DuckDBPyConnection] = None

    def connect(self) -> None:
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        self.con = duckdb.connect(self.db_path)
        self.con.execute(f"SET memory_limit='{DUCKDB_MEMORY_LIMIT}'")
        self.con.execute(f"SET threads={DUCKDB_THREADS}")

    def close(self) -> None:
        if self.con:
            self.con.close()
            self.con = None

    def cursor(self) -> duckdb.DuckDBPyConnection:
        if not self.con:
            raise RuntimeError("Database not connected")
        return self.con.cursor()

    def init_schema(self) -> None:
        if not self.con:
            raise RuntimeError("Database not connected")
        self._create_sequences()

        self.con.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY DEFAULT nextval('user_id_seq'),
                username VARCHAR UNIQUE NOT NULL,
                password_hash VARCHAR NOT NULL,
                created_at TIMESTAMP DEFAULT current_timestamp,
                daily_new_cards_limit INTEGER DEFAULT 20,
                theme VARCHAR DEFAULT 'light'
            )
        """)

        self.con.execute("""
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

        self.con.execute("""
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

        self.con.execute("""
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
        self._create_indexes()

    def _create_sequences(self) -> None:
        for seq in ["user_id_seq", "progress_id_seq", "review_id_seq"]:
            try:
                self.con.execute(f"CREATE SEQUENCE IF NOT EXISTS {seq}")
            except duckdb.CatalogException:
                pass

    def _create_indexes(self) -> None:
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
                self.con.execute(
                    f"CREATE INDEX IF NOT EXISTS {name} ON {table} ({columns})"
                )
            except duckdb.CatalogException:
                pass


db = DatabaseManager()


def get_db() -> duckdb.DuckDBPyConnection:
    cursor = db.cursor()
    try:
        yield cursor
    finally:
        cursor.close()
