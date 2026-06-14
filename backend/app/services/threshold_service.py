from datetime import datetime

from sqlalchemy.orm import Session

from app.config.settings import settings
from app.models.flagged_number import FlaggedNumber
from app.models.phone_number import PhoneNumber, PhoneNumberStatus
from app.utils.logger import logger


def evaluate_thresholds(db: Session, phone_number: PhoneNumber) -> PhoneNumberStatus:
    score = phone_number.current_reputation_score
    status = PhoneNumberStatus.NORMAL

    if score >= settings.flagged_threshold and phone_number.report_count >= 2:
        status = PhoneNumberStatus.FLAGGED
    elif score >= settings.review_threshold:
        status = PhoneNumberStatus.REVIEW
    elif score >= settings.watch_threshold:
        status = PhoneNumberStatus.WATCH

    if status != phone_number.status:
        logger.info(
            "Updating phone number status %s -> %s for %s",
            phone_number.status.value,
            status.value,
            phone_number.phone_number,
        )
    phone_number.status = status
    phone_number.updated_at = datetime.utcnow()
    db.add(phone_number)
    db.flush()

    if status == PhoneNumberStatus.FLAGGED:
        _mark_flagged(db, phone_number)
    else:
        _resolve_flagged(db, phone_number)

    return status


def _mark_flagged(db: Session, phone_number: PhoneNumber) -> None:
    flagged = (
        db.query(FlaggedNumber)
        .filter(FlaggedNumber.phone_number_id == phone_number.id, FlaggedNumber.active.is_(True))
        .first()
    )
    if flagged:
        flagged.final_score = phone_number.current_reputation_score
        flagged.flag_reason = "Auto-flagged after reputation threshold was exceeded"
        flagged.flagged_at = datetime.utcnow()
    else:
        flagged = FlaggedNumber(
            phone_number_id=phone_number.id,
            final_score=phone_number.current_reputation_score,
            flag_reason="Auto-flagged after reputation threshold was exceeded",
            active=True,
        )
        db.add(flagged)
    db.flush()


def _resolve_flagged(db: Session, phone_number: PhoneNumber) -> None:
    flagged = (
        db.query(FlaggedNumber)
        .filter(FlaggedNumber.phone_number_id == phone_number.id, FlaggedNumber.active.is_(True))
        .first()
    )
    if flagged:
        flagged.active = False
        db.add(flagged)
        logger.info("Deactivated flagged number record for %s", phone_number.phone_number)
    db.flush()
