from __future__ import annotations

from pathlib import Path

from app.services.ai.dataset_loader import load_dataset
from app.services.ai.model_trainer import train_model


def main() -> None:
    print("Loading fraud detection dataset...")
    dataset = load_dataset()
    print(f"Loaded dataset with {len(dataset)} rows.")

    result = train_model(dataset)

    print("Training complete.")
    print(f"Model saved to: {result['model_path']}")
    print(f"Vectorizer saved to: {result['vectorizer_path']}")
    print(f"Metrics saved to: {result['metrics_path']}")
    print("Evaluation metrics:")
    for metric in ["accuracy", "precision", "recall", "f1_score"]:
        print(f"  {metric}: {result['metrics'][metric]:.4f}")


if __name__ == "__main__":
    main()
