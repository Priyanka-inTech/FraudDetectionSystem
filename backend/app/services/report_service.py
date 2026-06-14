from datetime import datetime

from sqlalchemy.orm import Session

from app.models.call_report import CallReport
from app.models.phone_number import PhoneNumber
from app.services import feedback_service, phone_number_service, reputation_service, threshold_service, verification_service
from app.services.verification_service import is_verified_number
from app.utils.logger import logger


def create_report(db: Session, phone_number_value: str, transcript: str, risk_score: float, scam_category: str | None, detected_keywords: list[str] | None, evidence_snapshot: dict | None) -> CallReport:
    if is_verified_number(db, phone_number_value):
        logger.warning("Report submitted for verified phone number %s, skipping analysis", phone_number_value)
        raise ValueError("Verified numbers are ignored by the fraud analysis workflow.")

    phone_number = phone_number_service.get_or_create_phone_number(db, phone_number_value)
    report = CallReport(
        phone_number_id=phone_number.id,
        transcript=transcript,
        risk_score=risk_score,
        scam_category=scam_category,
        detected_keywords=detected_keywords or [],
        evidence_snapshot=evidence_snapshot or {},
    )
    db.add(report)
    db.flush()

    phone_number_service.increment_report_count(db, phone_number)
    reputation_service.record_report_signals(db, phone_number, report)
    reputation_service.recalculate_reputation_score(db, phone_number)
    threshold_service.evaluate_thresholds(db, phone_number)

    db.commit()
    db.refresh(report)
    db.refresh(phone_number)
    logger.info("Created report %s for phone number %s", report.id, phone_number.phone_number)
    return report


def get_report(db: Session, report_id: int) -> CallReport | None:
    return db.query(CallReport).filter(CallReport.id == report_id).first()
