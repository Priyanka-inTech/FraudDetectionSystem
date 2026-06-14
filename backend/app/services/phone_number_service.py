from datetime import datetime

from sqlalchemy.orm import Session

from app.models.phone_number import PhoneNumber, PhoneNumberStatus


def get_phone_number_by_value(db: Session, phone_number: str) -> PhoneNumber | None:
    return db.query(PhoneNumber).filter(PhoneNumber.phone_number == phone_number).first()


def get_or_create_phone_number(db: Session, phone_number: str) -> PhoneNumber:
    record = get_phone_number_by_value(db, phone_number)
    if record:
        return record

    record = PhoneNumber(phone_number=phone_number, status=PhoneNumberStatus.NORMAL)
    db.add(record)
    db.flush()
    return record


def update_phone_status(db: Session, phone_number: PhoneNumber, status: PhoneNumberStatus) -> None:
    phone_number.status = status
    phone_number.updated_at = datetime.utcnow()
    db.add(phone_number)


def increment_report_count(db: Session, phone_number: PhoneNumber) -> None:
    phone_number.report_count += 1
    phone_number.updated_at = datetime.utcnow()
    db.add(phone_number)


def refresh_phone_number(db: Session, phone_number: PhoneNumber) -> PhoneNumber:
    db.refresh(phone_number)
    return phone_number
