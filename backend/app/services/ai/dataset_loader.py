"""
Dataset Loader Module

Handles loading, validating, and managing training datasets for fraud detection models.

This module is responsible for locating the fraud transcript dataset, validating required
schema columns, normalizing labels, and returning a clean pandas DataFrame for training.
"""

from __future__ import annotations

from pathlib import Path
import csv

import pandas as pd

DATASET_FILE_NAME = "fraud_detection_dataset.csv"
REQUIRED_COLUMNS = {"transcript", "label", "category"}
ALLOWED_LABELS = {"fraud", "legitimate"}


def get_default_dataset_path() -> Path:
    """Return the default dataset file path from the repository root."""
    repository_root = Path(__file__).resolve().parents[4]
    return repository_root / "datasets" / "transcripts" / DATASET_FILE_NAME


def _load_csv_with_python_engine(path: Path) -> pd.DataFrame:
    with path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.reader(handle, quoting=csv.QUOTE_MINIMAL, skipinitialspace=True)
        try:
            header = next(reader)
        except StopIteration:
            raise ValueError(f"Dataset file at {path} is empty.")

        if not header:
            raise ValueError(f"Dataset file at {path} contains an empty header row.")

        missing_columns = REQUIRED_COLUMNS - set(header)
        if missing_columns:
            raise ValueError(
                f"Dataset file is missing required columns: {sorted(missing_columns)}"
            )

        rows = []
        invalid_lines = []
        for line_number, row in enumerate(reader, start=2):
            if len(row) != len(header):
                invalid_lines.append(line_number)
                continue
            rows.append(row)

    if invalid_lines:
        print(
            f"Warning: skipped malformed CSV rows at lines {invalid_lines}."
            " These rows were not loaded into the dataset."
        )

    return pd.DataFrame(rows, columns=header)


def load_dataset(dataset_path: str | Path | None = None) -> pd.DataFrame:
    """Load and validate the fraud detection dataset from CSV."""
    path = Path(dataset_path) if dataset_path else get_default_dataset_path()
    if not path.exists():
        raise FileNotFoundError(f"Dataset file not found at {path}")

    try:
        df = pd.read_csv(path)
    except pd.errors.ParserError:
        df = _load_csv_with_python_engine(path)

    missing_columns = REQUIRED_COLUMNS - set(df.columns)
    if missing_columns:
        raise ValueError(
            f"Dataset file is missing required columns: {sorted(missing_columns)}"
        )

    df = df.dropna(subset=["transcript", "label"]).copy()
    df["transcript"] = df["transcript"].astype(str).str.strip()
    df["label"] = df["label"].astype(str).str.strip().str.lower()

    if df.empty:
        raise ValueError("Dataset contains no valid rows after dropping missing transcripts or labels.")

    df = df.loc[~df["transcript"].duplicated(keep="first")].reset_index(drop=True)

    invalid_labels = sorted(set(df["label"].unique()) - ALLOWED_LABELS)
    if invalid_labels:
        raise ValueError(
            f"Dataset contains unexpected label values: {invalid_labels}."
            f" Expected labels are {sorted(ALLOWED_LABELS)}."
        )

    return df
