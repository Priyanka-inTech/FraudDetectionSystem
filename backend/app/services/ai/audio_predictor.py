from __future__ import annotations

from app.services.ai.predictor import predict_transcript
from app.services.ai.speech_to_text import transcribe_audio
from app.utils.logger import logger


def predict_audio(audio_path: str) -> dict[str, object]:
    """
    Transcribe an audio file and predict whether it contains fraud.

    Workflow:
    1. Transcribe the audio file to text using Whisper.
    2. Validate the transcript is not empty.
    3. Pass the transcript to the fraud predictor.
    4. Return a dictionary with transcript and prediction results.

    Args:
        audio_path: Path to an audio file (MP3, WAV, OGG, FLAC, etc.).

    Returns:
        A dictionary containing:
        - transcript (str): The transcribed audio text.
        - prediction (str): Either "fraud" or "legitimate".
        - fraud_probability (float): Fraud probability as percentage (0-100).
        - legitimate_probability (float): Legitimate probability as percentage (0-100).
        - risk_level (str): One of "LOW", "MEDIUM", or "HIGH".

    Raises:
        ValueError: If audio file path is invalid, transcription fails, transcript is empty, or prediction fails.
    """
    logger.info("Starting audio prediction for file: %s", audio_path)
    try:
        transcript = transcribe_audio(audio_path)
    except ValueError as exc:
        logger.error("Transcription failed for audio file %s: %s", audio_path, exc)
        raise

    if not transcript or not transcript.strip():
        logger.error("Transcription returned an empty transcript for audio file %s", audio_path)
        raise ValueError(f"Transcription for '{audio_path}' returned an empty or whitespace-only text.")

    logger.info("Transcription completed for audio file %s, length=%d", audio_path, len(transcript))

    try:
        prediction_result = predict_transcript(transcript)
    except ValueError as exc:
        logger.error("Prediction failed for audio file %s: %s", audio_path, exc)
        raise

    result = {
        "transcript": transcript,
        **prediction_result,
    }
    logger.info("Audio prediction completed for file: %s, prediction=%s", audio_path, result["prediction"])
    return result
