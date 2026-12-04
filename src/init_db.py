"""Create the database and fill input_data with rows to score.

Usage:
    python -m src.init_db            # create tables + load Iris features
    python -m src.init_db --reset    # drop everything and start over
"""
import argparse

from sklearn.datasets import load_iris

from src.config import DB_PATH, FEATURE_COLUMNS
from src.db import create_tables, get_connection


def load_input_data(conn, n_rows: int | None = None) -> int:
    """Insert Iris features (without the label) into input_data."""
    X = load_iris().data
    if n_rows is not None:
        X = X[:n_rows]
    placeholders = ", ".join("?" for _ in FEATURE_COLUMNS)
    conn.executemany(
        f"INSERT INTO input_data ({', '.join(FEATURE_COLUMNS)}) VALUES ({placeholders})",
        [tuple(map(float, row)) for row in X],
    )
    conn.commit()
    return len(X)


def main() -> None:
    parser = argparse.ArgumentParser(description="Initialise the pipeline database")
    parser.add_argument("--reset", action="store_true", help="drop existing tables first")
    args = parser.parse_args()

    conn = get_connection()
    if args.reset:
        conn.executescript("DROP TABLE IF EXISTS predictions; DROP TABLE IF EXISTS input_data;")
    create_tables(conn)

    existing = conn.execute("SELECT COUNT(*) FROM input_data").fetchone()[0]
    if existing == 0:
        n = load_input_data(conn)
        print(f"Inserted {n} rows into input_data")
    else:
        print(f"input_data already has {existing} rows - nothing inserted")
    conn.close()
    print(f"Database ready: {DB_PATH}")


if __name__ == "__main__":
    main()
