from fastapi import APIRouter, HTTPException

from app.schemas.ai_prediction import AIPredictionRequest, AIPredictionResponse
from app.services.ai.predictor import predict_transcript
from app.utils.logger import logger

router = APIRouter(prefix="/api/v1", tags=["AI Prediction"])


@router.post("/predict", response_model=AIPredictionResponse)
def predict_endpoint(payload: AIPredictionRequest) -> AIPredictionResponse:
    logger.info("Received AI prediction request")
    try:
        result = predict_transcript(payload.transcript)
    except ValueError as exc:
        logger.warning("Prediction request validation failed: %s", exc)
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except RuntimeError as exc:
        logger.error("Prediction model unavailable: %s", exc)
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        logger.exception("Unexpected error during prediction: %s", exc)
        raise HTTPException(status_code=500, detail="Internal server error") from exc

    return AIPredictionResponse(**result)
