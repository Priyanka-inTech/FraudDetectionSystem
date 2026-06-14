from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.dependencies import get_db
from app.schemas.reports import ReportCreate, ReportResponse
from app.services.report_service import create_report, get_report
from app.models.phone_number import PhoneNumber
from app.models.call_report import CallReport

router = APIRouter(prefix="/api/v1/reports", tags=["Reports"])


@router.post("", response_model=ReportResponse)
def create_call_report(payload: ReportCreate, db: Session = Depends(get_db)) -> ReportResponse:
    try:
        report = create_report(
            db,
            payload.phone_number,
            payload.transcript,
            payload.risk_score,
            payload.scam_category,
            payload.detected_keywords,
            payload.evidence_snapshot,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    phone_number = db.query(PhoneNumber).filter(PhoneNumber.id == report.phone_number_id).first()
    if phone_number is None:
        raise HTTPException(status_code=500, detail="Associated phone number record missing")

    return ReportResponse(
        id=report.id,
        phone_number=phone_number.phone_number,
        transcript=report.transcript,
        risk_score=report.risk_score,
        scam_category=report.scam_category,
        detected_keywords=report.detected_keywords,
        evidence_snapshot=report.evidence_snapshot,
        created_at=report.created_at,
    )


@router.get("/{report_id}", response_model=ReportResponse)
def read_call_report(report_id: int, db: Session = Depends(get_db)) -> ReportResponse:
    report = get_report(db, report_id)
    if report is None:
        raise HTTPException(status_code=404, detail="Report not found")

    phone_number = db.query(PhoneNumber).filter(PhoneNumber.id == report.phone_number_id).first()
    if phone_number is None:
        raise HTTPException(status_code=500, detail="Associated phone number record missing")

    return ReportResponse(
        id=report.id,
        phone_number=phone_number.phone_number,
        transcript=report.transcript,
        risk_score=report.risk_score,
        scam_category=report.scam_category,
        detected_keywords=report.detected_keywords,
        evidence_snapshot=report.evidence_snapshot,
        created_at=report.created_at,
    )
