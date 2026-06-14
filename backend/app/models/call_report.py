from datetime import datetime

from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, JSON, String

from app.database import Base


class CallReport(Base):
    __tablename__ = "call_reports"

    id = Column(Integer, primary_key=True, index=True)
    phone_number_id = Column(Integer, ForeignKey("phone_numbers.id"), nullable=False)
    transcript = Column(String, nullable=False)
    risk_score = Column(Float, nullable=False)
    scam_category = Column(String, nullable=True)
    detected_keywords = Column(JSON, nullable=True)
    evidence_snapshot = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
