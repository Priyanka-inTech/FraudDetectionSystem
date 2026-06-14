from datetime import datetime
from typing import Any, List

from pydantic import BaseModel


class ReputationSignalResponse(BaseModel):
    signal_type: str
    points_awarded: int
    description: str
    created_at: datetime


class ReputationResponse(BaseModel):
    phone_number: str
    status: str
    current_reputation_score: float
    report_count: int
    recent_signals: List[ReputationSignalResponse]
