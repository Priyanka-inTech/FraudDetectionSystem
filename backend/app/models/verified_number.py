from datetime import datetime

from sqlalchemy import Column, DateTime, String

from app.database import Base


class VerifiedNumber(Base):
    __tablename__ = "verified_numbers"

    id = Column(String, primary_key=True)
    phone_number = Column(String, unique=True, index=True, nullable=False)
    organization_name = Column(String, nullable=True)
    category = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
