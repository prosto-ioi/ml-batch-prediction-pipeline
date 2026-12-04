"""Print the latest predictions joined with their input rows.

Usage:
    python -m src.show_results --limit 10
"""
import argparse

import pandas as pd

from src.config import FEATURE_COLUMNS
from src.db import get_connection


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, default=10)
    args = parser.parse_args()

    conn = get_connection()
    total_in = conn.execute("SELECT COUNT(*) FROM input_data").fetchone()[0]
    total_pred = conn.execute("SELECT COUNT(*) FROM predictions").fetchone()[0]
    cols = ", ".join(f"i.{c}" for c in FEATURE_COLUMNS)
    df = pd.read_sql_query(
        f"""SELECT p.id, {cols}, p.prediction, p.prediction_timestamp
            FROM predictions p JOIN input_data i ON i.id = p.id
            ORDER BY p.id DESC LIMIT ?""",
        conn, params=(args.limit,),
    )
    conn.close()
    print(f"input_data rows: {total_in} | predictions rows: {total_pred} | "
          f"pending: {total_in - total_pred}\n")
    print(df.to_string(index=False))


if __name__ == "__main__":
    main()
