"""Train the ML model once and save it to models/model.joblib.

Usage:
    python -m src.train_model
"""
from datetime import datetime, timezone

import joblib
import pandas as pd
from sklearn.datasets import load_iris
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from src.config import CLASS_NAMES, FEATURE_COLUMNS, MODEL_PATH


def train() -> float:
    iris = load_iris()
    X = pd.DataFrame(iris.data, columns=FEATURE_COLUMNS)
    y = iris.target

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    model = Pipeline([
        ("scaler", StandardScaler()),
        ("clf", RandomForestClassifier(n_estimators=200, random_state=42)),
    ])
    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)
    acc = accuracy_score(y_test, y_pred)
    print(f"Test accuracy: {acc:.3f}")
    print(classification_report(y_test, y_pred, target_names=CLASS_NAMES))

    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(
        {
            "model": model,
            "feature_columns": FEATURE_COLUMNS,
            "class_names": CLASS_NAMES,
            "trained_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "test_accuracy": acc,
        },
        MODEL_PATH,
    )
    print(f"Model saved to {MODEL_PATH}")
    return acc


if __name__ == "__main__":
    train()
