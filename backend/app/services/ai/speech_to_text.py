from __future__ import annotations

from pathlib import Path

from app.utils.logger import logger

try:
    import whisper
except ImportError as exc:
    raise ImportError(
        "The openai-whisper package is required for speech-to-text. Install it with `pip install openai-whisper`."
    ) from exc

_MODEL: whisper.Whisper | None = None


def _load_whisper_model() -> whisper.Whisper:
    global _MODEL
    if _MODEL is None:
        logger.info("Loading Whisper speech-to-text model 'base'")
        _MODEL = whisper.load_model("base")
        logger.info("Whisper model loaded successfully")
    return _MODEL


def transcribe_audio(audio_path: str) -> str:
    if not isinstance(audio_path, str) or not audio_path.strip():
        raise ValueError("Audio path must be a non-empty string.")

    path = Path(audio_path)
    if not path.exists() or not path.is_file():
        raise ValueError(f"Audio file does not exist: {audio_path}")

    model = _load_whisper_model()
    logger.info("Starting transcription for audio file: %s", audio_path)
    try:
        result = model.transcribe(str(path))
    except Exception as exc:
        logger.exception("Whisper transcription failed for %s", audio_path)
        raise ValueError(
            f"Failed to transcribe audio file '{audio_path}': {exc}"
        ) from exc

    transcript = result.get("text", "")
    if not isinstance(transcript, str):
        logger.warning(
            "Whisper transcription returned a non-text result for %s", audio_path
        )
        raise ValueError(
            f"Transcription for '{audio_path}' did not return transcript text."
        )

    transcript = transcript.strip()
    logger.info("Completed transcription for audio file: %s", audio_path)
    return transcript
