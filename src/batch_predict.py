"""Batch prediction job.

Steps:
    1. connect to the database
    2. read input rows that do not have a prediction yet
    3. load the trained model
    4. generate predictions
    5. write results into the predictions table

Only NEW rows are scored on every run, so the job is safe to run on a schedule
again and again (idempotent). Use --all to re-score everything.

Usage:
    python -m src.batch_predict
    python -m src.batch_predict --all
"""
import argparse
import logging
import sys
from datetime import datetime, timezone

import joblib
import pandas as pd

from src.config import DB_PATH, FEATURE_COLUMNS, LOG_DIR, MODEL_PATH
from src.db import create_tables, get_connection

LOG_DIR.mkdir(parents=True, exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(LOG_DIR / "batch_predict.log", encoding="utf-8"),
        logging.StreamHandler(sys.stdout),
    ],
)
log = logging.getLogger("batch_predict")


def read_new_inputs(conn, rescore_all: bool = False) -> pd.DataFrame:
    cols = ", ".join(f"i.{c}" for c in FEATURE_COLUMNS)
    if rescore_all:
        query = f"SELECT i.id, {cols} FROM input_data i ORDER BY i.id"
    else:
        query = f"""
            SELECT i.id, {cols}
            FROM input_data i
            LEFT JOIN predictions p ON p.id = i.id
            WHERE p.id IS NULL
            ORDER BY i.id
        """
    return pd.read_sql_query(query, conn)


def load_model():
    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"Model not found at {MODEL_PATH}. Run `python -m src.train_model` first."
        )
    return joblib.load(MODEL_PATH)


def write_predictions(conn, ids, labels) -> int:
    ts = datetime.now(timezone.utc).isoformat(timespec="seconds")
    rows = [(int(i), str(lbl), ts) for i, lbl in zip(ids, labels)]
    # INSERT OR REPLACE -> re-running with --all updates instead of failing on duplicates
    conn.executemany(
        "INSERT OR REPLACE INTO predictions (id, prediction, prediction_timestamp) VALUES (?, ?, ?)",
        rows,
    )
    conn.commit()
    return len(rows)


def run_batch(rescore_all: bool = False) -> int:
    log.info("Batch job started (db=%s)", DB_PATH)
    conn = get_connection()
    try:
        create_tables(conn)
        df = read_new_inputs(conn, rescore_all)
        if df.empty:
            log.info("No new rows to score - nothing to do")
            return 0
        log.info("Read %d new rows from input_data", len(df))

        bundle = load_model()
        model = bundle["model"]
        class_names = bundle["class_names"]

        y_pred = model.predict(df[bundle["feature_columns"]])
        labels = [class_names[int(p)] for p in y_pred]

        n = write_predictions(conn, df["id"], labels)
        log.info("Wrote %d predictions. Distribution: %s",
                 n, pd.Series(labels).value_counts().to_dict())
        return n
    except Exception:
        log.exception("Batch job failed")
        raise
    finally:
        conn.close()


def main() -> None:
    parser = argparse.ArgumentParser(description="Run batch predictions")
    parser.add_argument("--all", action="store_true", help="re-score all rows, not only new ones")
    args = parser.parse_args()
    run_batch(rescore_all=args.all)


if __name__ == "__main__":
    main()
