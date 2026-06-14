from __future__ import annotations

from pathlib import Path

import pandas as pd

from app.services.ai.dataset_loader import load_dataset
from app.services.ai.model_trainer import train_model
from app.services.ai.predictor import predict_transcript


def validate_dataset(df: pd.DataFrame) -> None:
    print("Dataset validation")
    print("------------------")
    print(f"Total rows: {len(df)}")
    print(f"Fraud count: {int((df['label'] == 'fraud').sum())}")
    print(f"Legitimate count: {int((df['label'] == 'legitimate').sum())}")
    print("Category distribution:")
    print(df["category"].fillna("<missing>").value_counts().to_string())
    print()
    print("Null values:")
    print(df.isna().sum())
    print()
    duplicate_count = df['transcript'].duplicated(keep=False).sum()
    print(f"Exact duplicate transcript rows: {duplicate_count}")
    invalid_labels = sorted(set(df["label"].unique()) - {"fraud", "legitimate"})
    print(f"Invalid labels: {invalid_labels}")
    print("------------------")


def main() -> None:
    dataset_path = Path(__file__).resolve().parents[1] / "datasets" / "transcripts" / "fraud_detection_dataset.csv"
    print(f"Loading dataset from {dataset_path}")
    dataset = load_dataset(dataset_path)
    validate_dataset(dataset)

    cleaned = dataset.copy()
    cleaned = cleaned.dropna(subset=["transcript", "label"]).copy()
    cleaned["transcript"] = cleaned["transcript"].astype(str).str.strip()
    cleaned["label"] = cleaned["label"].astype(str).str.strip().str.lower()
    cleaned = cleaned.loc[~cleaned["transcript"].duplicated(keep="first")].reset_index(drop=True)
    cleaned = cleaned[cleaned["label"].isin(["fraud", "legitimate"])].reset_index(drop=True)

    print()
    print("Dataset after cleaning")
    print("----------------------")
    print(f"Rows after cleaning: {len(cleaned)}")
    print(f"Fraud count: {int((cleaned['label'] == 'fraud').sum())}")
    print(f"Legitimate count: {int((cleaned['label'] == 'legitimate').sum())}")
    print()

    training_result = train_model(cleaned)

    print()
    print("Retraining complete")
    print(f"Model path: {training_result['model_path']}")
    print(f"Vectorizer path: {training_result['vectorizer_path']}")
    print(f"Metrics path: {training_result['metrics_path']}")
    metrics = training_result["metrics"]
    print("Evaluation metrics:")
    print(f"  accuracy: {metrics['accuracy']:.4f}")
    print(f"  precision: {metrics['precision']:.4f}")
    print(f"  recall: {metrics['recall']:.4f}")
    print(f"  f1_score: {metrics['f1_score']:.4f}")
    print("Confusion matrix:")
    print(metrics["confusion_matrix"])
    print()
    print("Prediction verification")
    print("-----------------------")

    examples = [
        "Sir please share the OTP sent to your mobile",
        "Your KYC has expired, click the link and update details",
        "Your package will arrive tomorrow before 5 PM",
        "This is a reminder for your doctor appointment tomorrow",
    ]

    for text in examples:
        prediction = predict_transcript(text)
        print(f"Input: {text}")
        print(f"  prediction: {prediction['prediction']}")
        print(f"  fraud_probability: {prediction['fraud_probability']}")
        print(f"  legitimate_probability: {prediction['legitimate_probability']}")
        print(f"  risk_level: {prediction['risk_level']}")
        print()

    print("Final report")
    print("------------")
    print(f"Dataset rows after cleaning: {len(cleaned)}")
    print(f"Fraud count: {int((cleaned['label'] == 'fraud').sum())}")
    print(f"Legitimate count: {int((cleaned['label'] == 'legitimate').sum())}")
    print(f"Accuracy: {metrics['accuracy']:.4f}")
    print(f"Precision: {metrics['precision']:.4f}")
    print(f"Recall: {metrics['recall']:.4f}")
    print(f"F1 Score: {metrics['f1_score']:.4f}")
    print(f"Model artifacts saved in {Path(training_result['model_path']).parent}")
    print("Retraining completed successfully")


if __name__ == "__main__":
    main()
