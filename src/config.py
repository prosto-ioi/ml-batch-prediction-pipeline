"""Central configuration for the batch prediction pipeline.

All paths are resolved relative to the project root, so scripts work no matter
which directory they are launched from (important for cron / Task Scheduler,
which start jobs in a different working directory).
"""
import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DB_PATH = Path(os.getenv("DB_PATH", PROJECT_ROOT / "data" / "pipeline.db"))
MODEL_PATH = Path(os.getenv("MODEL_PATH", PROJECT_ROOT / "models" / "model.joblib"))
LOG_DIR = Path(os.getenv("LOG_DIR", PROJECT_ROOT / "logs"))

# How often the scheduler runs the batch job (minutes)
SCHEDULE_INTERVAL_MINUTES = int(os.getenv("SCHEDULE_INTERVAL_MINUTES", "5"))

# Feature columns of the input_data table (Iris dataset).
# Each feature is stored in its own column, as required by the task.
FEATURE_COLUMNS = [
    "sepal_length",
    "sepal_width",
    "petal_length",
    "petal_width",
]

# Human-readable class names for the integer predictions
CLASS_NAMES = ["setosa", "versicolor", "virginica"]
