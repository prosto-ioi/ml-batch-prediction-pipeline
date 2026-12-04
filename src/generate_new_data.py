"""Simulate new data arriving in the database (like new customers / new orders
in a real system). Adds N random flower measurements to input_data so that
each scheduled run has something new to score.

Usage:
    python -m src.generate_new_data --rows 10
"""
import argparse

import numpy as np
from sklearn.datasets import load_iris

from src.config import FEATURE_COLUMNS
from src.db import create_tables, get_connection


def add_random_rows(n_rows: int = 10, seed: int | None = None) -> int:
    rng = np.random.default_rng(seed)
    X = load_iris().data
    # pick real samples and add small noise -> realistic new measurements
    idx = rng.integers(0, len(X), size=n_rows)
    noise = rng.normal(0, 0.15, size=(n_rows, X.shape[1]))
    new = np.clip(X[idx] + noise, 0.1, None).round(2)

    conn = get_connection()
    create_tables(conn)
    placeholders = ", ".join("?" for _ in FEATURE_COLUMNS)
    conn.executemany(
        f"INSERT INTO input_data ({', '.join(FEATURE_COLUMNS)}) VALUES ({placeholders})",
        [tuple(map(float, r)) for r in new],
    )
    conn.commit()
    conn.close()
    return n_rows


def main() -> None:
    parser = argparse.ArgumentParser(description="Insert simulated new rows")
    parser.add_argument("--rows", type=int, default=10)
    args = parser.parse_args()
    n = add_random_rows(args.rows)
    print(f"Inserted {n} new rows into input_data")


if __name__ == "__main__":
    main()
