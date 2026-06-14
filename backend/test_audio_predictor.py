from __future__ import annotations

import argparse
import json
from pathlib import Path

from app.services.ai.audio_predictor import predict_audio


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Predict fraud likelihood from an audio file using Whisper transcription and AI model.",
    )
    parser.add_argument(
        "audio_path",
        help="Path to the audio file to analyze",
    )
    args = parser.parse_args()

    audio_path = Path(args.audio_path)
    if not audio_path.exists() or not audio_path.is_file():
        raise SystemExit(f"Audio file not found: {audio_path}")

    print(f"\nAnalyzing audio: {audio_path}\n")
    result = predict_audio(str(audio_path))

    print("Audio Prediction Result:")
    print("=" * 60)
    print(json.dumps(result, indent=2))
    print("=" * 60)


if __name__ == "__main__":
    main()
