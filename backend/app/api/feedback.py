from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.dependencies import get_db
from app.schemas.feedback import FeedbackCreate, FeedbackResponse
from app.services.feedback_service import submit_feedback

router = APIRouter(prefix="/api/v1/feedback", tags=["Feedback"])


@router.post("", response_model=FeedbackResponse)
def submit_user_feedback(payload: FeedbackCreate, db: Session = Depends(get_db)) -> FeedbackResponse:
    try:
        feedback = submit_feedback(db, payload.report_id, payload.feedback_type)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return FeedbackResponse(
        id=feedback.id,
        report_id=feedback.report_id,
        feedback_type=feedback.feedback_type,
        created_at=feedback.created_at,
    )
