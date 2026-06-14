from datetime import datetime
from typing import Any, List, Optional

from pydantic import BaseModel, Field


class ReportCreate(BaseModel):
    phone_number: str = Field(..., min_length=3)
    transcript: str = Field(..., min_length=1)
    risk_score: float = Field(..., ge=0.0, le=100.0)
    scam_category: Optional[str] = None
    detected_keywords: List[str] = []
    evidence_snapshot: Optional[dict[str, Any]] = None


class ReportResponse(BaseModel):
    id: int
    phone_number: str
    transcript: str
    risk_score: float
    scam_category: Optional[str]
    detected_keywords: List[str]
    evidence_snapshot: Optional[dict[str, Any]]
    created_at: datetime

    model_config = {
        "from_attributes": True,
    }
