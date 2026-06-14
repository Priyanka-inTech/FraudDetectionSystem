from __future__ import annotations

import argparse
from pathlib import Path

from app.services.ai.speech_to_text import transcribe_audio


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Transcribe an audio file using Whisper speech-to-text."
    )
    parser.add_argument(
        "audio_path",
        help="Path to the audio file to transcribe",
    )
    args = parser.parse_args()

    audio_path = Path(args.audio_path)
    if not audio_path.exists() or not audio_path.is_file():
        raise SystemExit(f"Audio file not found: {audio_path}")

    print(f"Transcribing audio: {audio_path}")
    transcript = transcribe_audio(str(audio_path))
    print("\nTranscript:\n")
    print(transcript)


if __name__ == "__main__":
    main()
