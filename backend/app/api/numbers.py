from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.dependencies import get_db
from app.models.phone_number import PhoneNumber, PhoneNumberStatus
from app.schemas.numbers import NumberVerificationResponse
from app.services import verification_service, phone_number_service
from app.services.verification_service import find_verified_entry

router = APIRouter(prefix="/api/v1/numbers", tags=["Numbers"])


@router.get("/verify/{phone_number}", response_model=NumberVerificationResponse)
def verify_number(phone_number: str, db: Session = Depends(get_db)) -> NumberVerificationResponse:
    verified_entry = find_verified_entry(db, phone_number)
    phone_record = phone_number_service.get_phone_number_by_value(db, phone_number)
    status = phone_record.status.value if phone_record is not None else PhoneNumberStatus.NORMAL.value

    if verified_entry:
        return NumberVerificationResponse(
            phone_number=phone_number,
            verified=True,
            organization_name=verified_entry.organization_name,
            category=verified_entry.category,
            status=status,
        )

    return NumberVerificationResponse(
        phone_number=phone_number,
        verified=False,
        organization_name=None,
        category=None,
        status=status,
    )
