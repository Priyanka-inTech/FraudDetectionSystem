from datetime import datetime
from enum import Enum

from sqlalchemy import Column, DateTime, Enum as SQLEnum, ForeignKey, Integer, String

from app.database import Base


class FeedbackType(str, Enum):
    SAFE = "SAFE"
    SUSPICIOUS = "SUSPICIOUS"
    SCAM = "SCAM"
    NOT_SUSPICIOUS = "NOT_SUSPICIOUS"


class UserFeedback(Base):
    __tablename__ = "user_feedback"

    id = Column(Integer, primary_key=True, index=True)
    report_id = Column(Integer, ForeignKey("call_reports.id"), nullable=False)
    feedback_type = Column(SQLEnum(FeedbackType), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
