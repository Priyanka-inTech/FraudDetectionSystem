from sqlalchemy.orm import Session

from app.models.call_report import CallReport
from app.models.phone_number import PhoneNumber
from app.models.user_feedback import UserFeedback
from app.services.reputation_service import record_feedback_signal, recalculate_reputation_score
from app.services.threshold_service import evaluate_thresholds
from app.services.phone_number_service import get_phone_number_by_value
from app.utils.logger import logger


def submit_feedback(db: Session, report_id: int, feedback_type: str) -> UserFeedback:
    report = db.query(CallReport).filter(CallReport.id == report_id).first()
    if report is None:
        raise ValueError("Report not found")

    phone_number = db.query(PhoneNumber).filter(PhoneNumber.id == report.phone_number_id).first()
    if phone_number is None:
        raise ValueError("Associated phone number not found")

    feedback = UserFeedback(report_id=report_id, feedback_type=feedback_type)
    db.add(feedback)
    db.flush()
    record_feedback_signal(db, phone_number, feedback_type)
    recalculate_reputation_score(db, phone_number)
    evaluate_thresholds(db, phone_number)

    db.commit()
    db.refresh(feedback)
    db.refresh(phone_number)
    logger.info("User feedback %s created for report %s", feedback_type, report_id)
    return feedback
