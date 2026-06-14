from sqlalchemy import func
from sqlalchemy.orm import Session

from app.config.settings import settings
from app.models.call_report import CallReport
from app.models.phone_number import PhoneNumber
from app.models.reputation_signal import ReputationSignal
from app.utils.logger import logger

KEYWORD_POINTS = {
    "otp": 2,
    "one time password": 2,
    "bank": 2,
    "account": 2,
    "upi": 2,
    "pin": 2,
}

FEEDBACK_POINTS = {
    "SAFE": -3,
    "SUSPICIOUS": 3,
    "SCAM": 6,
    "NOT_SUSPICIOUS": 0,
}


def compute_ai_risk_points(risk_score: float) -> int:
    if risk_score >= 90:
        return 8
    if risk_score >= 70:
        return 5
    if risk_score >= 40:
        return 2
    return 0


def compute_feedback_points(feedback_type: str) -> int:
    return FEEDBACK_POINTS.get(feedback_type, 0)


def compute_repeat_report_bonus(report_count: int) -> int:
    if report_count >= 5:
        return 10
    if report_count == 4:
        return 6
    if report_count == 3:
        return 4
    if report_count == 2:
        return 2
    return 0


def compute_keyword_signals(detected_keywords: list[str] | None, scam_category: str | None) -> list[tuple[str, int, str]]:
    signals: list[tuple[str, int, str]] = []
    normalized_keywords = [keyword.strip().lower() for keyword in (detected_keywords or []) if keyword]

    for keyword, points in KEYWORD_POINTS.items():
        if any(keyword in item for item in normalized_keywords):
            description = f"Detected suspicious keyword '{keyword}'"
            signals.append(("keyword", points, description))

    if scam_category:
        normalized_category = scam_category.strip().lower()
        if "otp" in normalized_category or "one time password" in normalized_category:
            signals.append(("keyword", 2, "Detected OTP scam category"))
        if "bank" in normalized_category or "account" in normalized_category:
            signals.append(("keyword", 2, "Detected bank detail request category"))
        if "upi" in normalized_category or "pin" in normalized_category:
            signals.append(("keyword", 2, "Detected UPI PIN request category"))

    unique_signals = {}
    for signal_type, points, description in signals:
        unique_signals[description] = (signal_type, points, description)

    return list(unique_signals.values())


def record_report_signals(db: Session, phone_number: PhoneNumber, report: CallReport) -> None:
    ai_points = compute_ai_risk_points(report.risk_score)
    repeat_bonus = compute_repeat_report_bonus(phone_number.report_count)

    if ai_points:
        db.add(
            ReputationSignal(
                phone_number_id=phone_number.id,
                signal_type="ai_risk",
                points_awarded=ai_points,
                description=f"AI risk score produced {ai_points} points",
            )
        )

    for _, points, description in compute_keyword_signals(report.detected_keywords, report.scam_category):
        db.add(
            ReputationSignal(
                phone_number_id=phone_number.id,
                signal_type="keyword",
                points_awarded=points,
                description=description,
            )
        )

    if repeat_bonus:
        db.add(
            ReputationSignal(
                phone_number_id=phone_number.id,
                signal_type="repeat_report",
                points_awarded=repeat_bonus,
                description=f"Repeat report bonus for report_count={phone_number.report_count}",
            )
        )

    db.flush()
    logger.debug(
        "Recorded reputation signals for report %s: ai_points=%s repeat_bonus=%s keywords=%s",
        report.id,
        ai_points,
        repeat_bonus,
        report.detected_keywords,
    )


def record_feedback_signal(db: Session, phone_number: PhoneNumber, feedback_type: str) -> None:
    points = compute_feedback_points(feedback_type)
    if feedback_type not in FEEDBACK_POINTS:
        raise ValueError(f"Invalid feedback type: {feedback_type}")

    description_map = {
        "SAFE": "User marked call safe",
        "SUSPICIOUS": "User marked call suspicious",
        "SCAM": "User marked call scam",
        "NOT_SUSPICIOUS": "User marked call not suspicious",
    }
    description = description_map.get(feedback_type, "User submitted feedback signal")

    db.add(
        ReputationSignal(
            phone_number_id=phone_number.id,
            signal_type="feedback",
            points_awarded=points,
            description=description,
        )
    )
    db.flush()
    logger.debug(
        "Recorded feedback signal for phone_number=%s feedback=%s points=%s",
        phone_number.phone_number,
        feedback_type,
        points,
    )


def recalculate_reputation_score(db: Session, phone_number: PhoneNumber) -> float:
    total_points = db.query(func.coalesce(func.sum(ReputationSignal.points_awarded), 0)).filter(
        ReputationSignal.phone_number_id == phone_number.id
    ).scalar() or 0

    normalized_score = min(max(int(total_points * 10), 0), 100)
    phone_number.current_reputation_score = float(normalized_score)
    db.add(phone_number)
    db.flush()
    logger.info(
        "Reputation recalculated for %s: total_points=%s normalized_score=%s",
        phone_number.phone_number,
        total_points,
        normalized_score,
    )
    return normalized_score


def build_reputation_context(db: Session, phone_number: PhoneNumber) -> dict:
    signals = (
        db.query(ReputationSignal)
        .filter(ReputationSignal.phone_number_id == phone_number.id)
        .order_by(ReputationSignal.created_at.desc())
        .limit(5)
        .all()
    )
    return {
        "phone_number": phone_number.phone_number,
        "status": phone_number.status.value,
        "current_reputation_score": phone_number.current_reputation_score,
        "report_count": phone_number.report_count,
        "recent_signals": [
            {
                "signal_type": signal.signal_type,
                "points_awarded": signal.points_awarded,
                "description": signal.description,
                "created_at": signal.created_at,
            }
            for signal in signals
        ],
    }
