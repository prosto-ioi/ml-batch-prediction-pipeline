"""End-to-end test: init DB -> train -> batch predict -> check predictions table.

Runs against a temporary database and model, so it never touches real data.
    python -m pytest -q        (or)        python -m unittest discover tests
"""
import importlib
import os
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path


class PipelineTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        tmp = Path(cls.tmp.name)
        os.environ["DB_PATH"] = str(tmp / "test.db")
        os.environ["MODEL_PATH"] = str(tmp / "model.joblib")
        os.environ["LOG_DIR"] = str(tmp / "logs")
        sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
        # reload so config picks up the env vars
        for name in ["src.config", "src.db", "src.init_db", "src.train_model",
                     "src.batch_predict", "src.generate_new_data"]:
            if name in sys.modules:
                importlib.reload(sys.modules[name])
        from src import batch_predict, db, generate_new_data, init_db, train_model
        cls.batch_predict, cls.db = batch_predict, db
        cls.gen, cls.init_db, cls.train = generate_new_data, init_db, train_model

    @classmethod
    def tearDownClass(cls):
        import logging
        logging.shutdown()
        cls.tmp.cleanup()

    def test_full_pipeline(self):
        conn = self.db.get_connection()
        self.db.create_tables(conn)
        self.init_db.load_input_data(conn)
        conn.close()

        acc = self.train.train()
        self.assertGreater(acc, 0.85)

        # first run scores all 150 rows
        self.assertEqual(self.batch_predict.run_batch(), 150)
        # second run: nothing new
        self.assertEqual(self.batch_predict.run_batch(), 0)
        # new data arrives -> only new rows are scored
        self.gen.add_random_rows(7, seed=1)
        self.assertEqual(self.batch_predict.run_batch(), 7)

        conn = sqlite3.connect(os.environ["DB_PATH"])
        n, n_null = conn.execute(
            "SELECT COUNT(*), SUM(prediction_timestamp IS NULL) FROM predictions"
        ).fetchone()
        labels = {r[0] for r in conn.execute("SELECT DISTINCT prediction FROM predictions")}
        conn.close()
        self.assertEqual(n, 157)
        self.assertEqual(n_null, 0)
        self.assertTrue(labels <= {"setosa", "versicolor", "virginica"})


if __name__ == "__main__":
    unittest.main()
