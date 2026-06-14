"""
Predictor Module

Handles inference on call transcripts using trained models.

This module loads the serialized TF-IDF vectorizer and fraud classifier once at
startup, then runs predictions on new transcript input.
"""

from __future__ import annotations

import logging
from pathlib import Path

import joblib
from sklearn.base import BaseEstimator
from sklearn.feature_extraction.text import TfidfVectorizer

from .preprocessing import clean_text

logger = logging.getLogger(__name__)

DATASET_MODEL_DIR = Path(__file__).resolve().parents[4] / "datasets" / "models"
MODEL_FILE_NAME = "fraud_classifier.joblib"
VECTORIZER_FILE_NAME = "fraud_vectorizer.joblib"

MODEL_PATH = DATASET_MODEL_DIR / MODEL_FILE_NAME
VECTORIZER_PATH = DATASET_MODEL_DIR / VECTORIZER_FILE_NAME

_model: BaseEstimator | None = None
_vectorizer: TfidfVectorizer | None = None


def _load_artifact(path: Path) -> object:
    if not path.exists():
        raise FileNotFoundError(f"Model artifact not found at {path}")

    logger.debug("Loading artifact from %s", path)
    return joblib.load(path)


def _load_models() -> None:
    global _model, _vectorizer
    if _model is not None and _vectorizer is not None:
        return

    try:
        _vectorizer = _load_artifact(VECTORIZER_PATH)
        _model = _load_artifact(MODEL_PATH)
        logger.info("Loaded fraud prediction artifacts from %s", DATASET_MODEL_DIR)
    except Exception as exc:
        logger.exception("Failed to load fraud prediction artifacts: %s", exc)
        _model = None
        _vectorizer = None


def _get_risk_level(percent: float) -> str:
    if percent < 40.0:
        return "LOW"
    if percent < 70.0:
        return "MEDIUM"
    return "HIGH"


def predict_transcript(transcript: str) -> dict[str, object]:
    if transcript is None:
        logger.warning("Received None transcript for prediction")
        raise ValueError("Transcript input must be a non-empty string.")

    if not isinstance(transcript, str):
        logger.warning("Received invalid transcript type: %s", type(transcript))
        raise ValueError("Transcript input must be a string.")

    cleaned = clean_text(transcript)
    if not cleaned:
        logger.warning("Received empty transcript after cleaning")
        raise ValueError("Transcript input must contain readable text.")

    if _vectorizer is None or _model is None:
        _load_models()

    if _vectorizer is None or _model is None:
        raise RuntimeError(
            "Prediction model is unavailable. Ensure trained artifacts exist in datasets/models."
        )

    try:
        vectorized = _vectorizer.transform([cleaned])
        probabilities = _model.predict_proba(vectorized)[0]
        classes = list(_model.classes_)
        prob_map = dict(zip(classes, probabilities))

        fraud_prob = float(prob_map.get("fraud", 0.0) * 100.0)
        legitimate_prob = float(prob_map.get("legitimate", 0.0) * 100.0)
        prediction = "fraud" if fraud_prob >= legitimate_prob else "legitimate"
        risk_level = _get_risk_level(fraud_prob)

        result = {
            "prediction": prediction,
            "fraud_probability": round(fraud_prob, 1),
            "legitimate_probability": round(legitimate_prob, 1),
            "risk_level": risk_level,
        }
        logger.info("Prediction result: %s", result)
        return result
    except Exception as exc:
        logger.exception("Failed to predict transcript: %s", exc)
        raise


# Initialize artifacts on import
_load_models()
