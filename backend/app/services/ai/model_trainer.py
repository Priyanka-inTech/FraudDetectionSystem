"""
Model Trainer Module

Handles training and evaluation of fraud classification models.

This module builds a TF-IDF + Logistic Regression pipeline, evaluates performance on a
held-out test set, and serializes trained artifacts for later inference.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.model_selection import train_test_split

from .preprocessing import clean_text

DEFAULT_OUTPUT_DIR = Path(__file__).resolve().parents[4] / "datasets" / "models"
MODEL_FILE_NAME = "fraud_classifier.joblib"
VECTORIZER_FILE_NAME = "fraud_vectorizer.joblib"
METRICS_FILE_NAME = "fraud_model_metrics.json"


def _write_artifact(artifact: Any, target_path: Path) -> None:
    target_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(artifact, target_path)


def _write_metrics(metrics: dict[str, Any], metrics_path: Path) -> None:
    metrics_path.parent.mkdir(parents=True, exist_ok=True)
    metrics_path.write_text(json.dumps(metrics, indent=2), encoding="utf-8")


def prepare_training_data(df: pd.DataFrame) -> tuple[pd.DataFrame, TfidfVectorizer, pd.Series]:
    if "transcript" not in df.columns or "label" not in df.columns:
        raise ValueError("DataFrame must include 'transcript' and 'label' columns.")

    data = df.copy()
    data["clean_text"] = data["transcript"].apply(clean_text)
    if data["clean_text"].str.strip().eq("").all():
        raise ValueError("All transcripts are empty after cleaning.")

    vectorizer = TfidfVectorizer(ngram_range=(1, 2), min_df=2, max_df=0.9)
    vectorizer.fit(data["clean_text"])
    return data, vectorizer, data["label"]


def train_model(
    dataset: pd.DataFrame,
    output_dir: str | Path | None = None,
    test_size: float = 0.2,
    random_state: int = 42,
) -> dict[str, Any]:
    output_path = Path(output_dir) if output_dir else DEFAULT_OUTPUT_DIR
    output_path.mkdir(parents=True, exist_ok=True)

    data, vectorizer, labels = prepare_training_data(dataset)
    features = vectorizer.transform(data["clean_text"])

    stratify = labels if labels.nunique() > 1 else None
    X_train, X_test, y_train, y_test = train_test_split(
        features,
        labels,
        test_size=test_size,
        random_state=random_state,
        stratify=stratify,
    )

    model = LogisticRegression(
        solver="liblinear",
        class_weight="balanced",
        max_iter=1000,
        random_state=random_state,
    )
    model.fit(X_train, y_train)

    predictions = model.predict(X_test)
    metrics = {
        "accuracy": accuracy_score(y_test, predictions),
        "precision": precision_score(y_test, predictions, pos_label="fraud", zero_division=0),
        "recall": recall_score(y_test, predictions, pos_label="fraud", zero_division=0),
        "f1_score": f1_score(y_test, predictions, pos_label="fraud", zero_division=0),
        "confusion_matrix": confusion_matrix(y_test, predictions, labels=["fraud", "legitimate"]).tolist(),
        "classification_report": classification_report(
            y_test,
            predictions,
            output_dict=True,
            zero_division=0,
        ),
    }

    model_path = output_path / MODEL_FILE_NAME
    vectorizer_path = output_path / VECTORIZER_FILE_NAME
    metrics_path = output_path / METRICS_FILE_NAME

    _write_artifact(model, model_path)
    _write_artifact(vectorizer, vectorizer_path)
    _write_metrics(metrics, metrics_path)

    return {
        "model_path": str(model_path.resolve()),
        "vectorizer_path": str(vectorizer_path.resolve()),
        "metrics_path": str(metrics_path.resolve()),
        "metrics": metrics,
    }
