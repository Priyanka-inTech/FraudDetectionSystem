from datetime import datetime
from typing import List

from pydantic import BaseModel


class FlaggedNumberResponse(BaseModel):
    phone_number: str
    final_score: float
    flag_reason: str
    flagged_at: datetime


class FlaggedNumbersListResponse(BaseModel):
    flagged_numbers: List[FlaggedNumberResponse]
