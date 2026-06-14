from datetime import datetime

from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Float, Integer, String

from app.database import Base


class FlaggedNumber(Base):
    __tablename__ = "flagged_numbers"

    id = Column(Integer, primary_key=True, index=True)
    phone_number_id = Column(Integer, ForeignKey("phone_numbers.id"), nullable=False, unique=True)
    final_score = Column(Float, nullable=False)
    flag_reason = Column(String, nullable=False)
    flagged_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    active = Column(Boolean, default=True, nullable=False)
