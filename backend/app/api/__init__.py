from fastapi import APIRouter

from app.api.ai_prediction import router as ai_prediction_router
from app.api.audio_prediction import router as audio_prediction_router
from app.api.feedback import router as feedback_router
from app.api.flagged import router as flagged_router
from app.api.health import router as health_router
from app.api.numbers import router as numbers_router
from app.api.reports import router as reports_router
from app.api.reputation import router as reputation_router

router = APIRouter()
router.include_router(health_router)
router.include_router(numbers_router)
router.include_router(reports_router)
router.include_router(feedback_router)
router.include_router(reputation_router)
router.include_router(flagged_router)
router.include_router(ai_prediction_router)
router.include_router(audio_prediction_router)