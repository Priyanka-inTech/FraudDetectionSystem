from sqlalchemy.orm import Session

from app.models.verified_number import VerifiedNumber


def is_verified_number(db: Session, phone_number: str) -> bool:
    return db.query(VerifiedNumber).filter(VerifiedNumber.phone_number == phone_number).first() is not None


def find_verified_entry(db: Session, phone_number: str) -> VerifiedNumber | None:
    return db.query(VerifiedNumber).filter(VerifiedNumber.phone_number == phone_number).first()
