from datetime import datetime

from pydantic import BaseModel, Field


class FeedbackCreate(BaseModel):
    report_id: int
    feedback_type: str = Field(..., pattern="^(SAFE|SUSPICIOUS|SCAM|NOT_SUSPICIOUS)$")


class FeedbackResponse(BaseModel):
    id: int
    report_id: int
    feedback_type: str
    created_at: datetime

    model_config = {
        "from_attributes": True,
    }
