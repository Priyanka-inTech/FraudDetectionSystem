"""
Preprocessing Module

Handles text preprocessing and feature engineering for fraud detection.

This module provides a consistent text cleaning function for model training and
inference pipelines.
"""

from __future__ import annotations

import re


URL_PATTERN = re.compile(r"https?://\S+|www\.\S+", flags=re.IGNORECASE)
EMAIL_PATTERN = re.compile(r"\S+@\S+")
PUNCTUATION_PATTERN = re.compile(r"[^\w\s]", flags=re.UNICODE)
WHITESPACE_PATTERN = re.compile(r"\s+")


def clean_text(text: str) -> str:
    """Clean a transcript string for training and inference.

    Cleaning steps include:
    - Normalizing to lowercase
    - Removing URLs and email addresses
    - Replacing punctuation with spaces
    - Collapsing repeated whitespace
    """
    if text is None:
        return ""

    cleaned = str(text).strip().lower()
    cleaned = URL_PATTERN.sub(" ", cleaned)
    cleaned = EMAIL_PATTERN.sub(" ", cleaned)
    cleaned = PUNCTUATION_PATTERN.sub(" ", cleaned)
    cleaned = WHITESPACE_PATTERN.sub(" ", cleaned)
    return cleaned.strip()
