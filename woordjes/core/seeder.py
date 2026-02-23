"""Seed the words table from the CSV file."""

import csv
from pathlib import Path

import duckdb

from woordjes.core.config import SEED_CSV_PATH


def seed_words(con: duckdb.DuckDBPyConnection) -> int:
    """Load Dutch words from CSV into the words table. Skips if already populated."""
    count = con.execute("SELECT COUNT(*) FROM words").fetchone()[0]
    if count > 0:
        return count

    csv_path = Path(SEED_CSV_PATH)
    if not csv_path.exists():
        raise FileNotFoundError(f"Seed CSV not found: {csv_path}")

    rows = []
    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append(
                (
                    int(row["id"]),
                    row["dutch"],
                    row["english"],
                    row.get("example_nl", ""),
                    row.get("example_en", ""),
                    row.get("part_of_speech", ""),
                    int(row["frequency_rank"]),
                    row.get("article", ""),
                )
            )

    con.executemany(
        """INSERT INTO words (id, dutch, english, example_nl, example_en,
           part_of_speech, frequency_rank, article) VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
        rows,
    )
    return len(rows)
