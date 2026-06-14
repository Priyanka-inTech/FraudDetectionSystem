import os
import tempfile

from fastapi import APIRouter, File, HTTPException, UploadFile

from app.schemas.audio_prediction import AudioPredictionResponse
from app.services.ai.audio_predictor import predict_audio
from app.utils.logger import logger

router = APIRouter(
    prefix="/api/v1",
    tags=["Audio Prediction"],
)

ALLOWED_EXTENSIONS = {".wav", ".mp3", ".m4a"}


@router.post(
    "/predict/audio",
    response_model=AudioPredictionResponse,
)
async def predict_audio_endpoint(file: UploadFile = File(...)):
    logger.info("Audio upload received: %s", file.filename)

    extension = os.path.splitext(file.filename)[1].lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Unsupported file type.",
        )

    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=extension,
        ) as temp_file:
            content = await file.read()
            temp_file.write(content)
            temp_path = temp_file.name

        logger.info("Temporary file created: %s", temp_path)

        result = predict_audio(temp_path)

        logger.info(
            "Audio prediction completed: %s",
            result["prediction"],
        )

        return result

    except ValueError as exc:
        logger.exception("Audio prediction validation failed")
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        )

    except RuntimeError as exc:
        logger.exception("Audio prediction service unavailable")
        raise HTTPException(
            status_code=503,
            detail=str(exc),
        )

    except Exception as exc:
        logger.exception("Unexpected audio prediction error")
        raise HTTPException(
            status_code=500,
            detail=str(exc),
        )

    finally:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)
            logger.info("Temporary file cleaned up")