from datetime import datetime
from enum import Enum

from sqlalchemy import Column, DateTime, Enum as SQLEnum, Float, Integer, String

from app.database import Base


class PhoneNumberStatus(str, Enum):
    NORMAL = "NORMAL"
    WATCH = "WATCH"
    REVIEW = "REVIEW"
    FLAGGED = "FLAGGED"


class PhoneNumber(Base):
    __tablename__ = "phone_numbers"

    id = Column(Integer, primary_key=True, index=True)
    phone_number = Column(String, unique=True, index=True, nullable=False)
    current_reputation_score = Column(Float, default=0.0, nullable=False)
    report_count = Column(Integer, default=0, nullable=False)
    status = Column(SQLEnum(PhoneNumberStatus), default=PhoneNumberStatus.NORMAL, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, nullable=False)
