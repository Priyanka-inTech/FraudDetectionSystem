from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.dependencies import get_db
from app.schemas.reputation import ReputationResponse
from app.services.phone_number_service import get_phone_number_by_value
from app.services.reputation_service import build_reputation_context

router = APIRouter(prefix="/api/v1/reputation", tags=["Reputation"])


@router.get("/{phone_number}", response_model=ReputationResponse)
def get_reputation(phone_number: str, db: Session = Depends(get_db)) -> ReputationResponse:
    phone_number_record = get_phone_number_by_value(db, phone_number)
    if phone_number_record is None:
        raise HTTPException(status_code=404, detail="Phone number not found")

    reputation_context = build_reputation_context(db, phone_number_record)
    return ReputationResponse(**reputation_context)
