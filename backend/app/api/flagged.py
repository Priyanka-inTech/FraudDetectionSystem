from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.dependencies import get_db
from app.models.flagged_number import FlaggedNumber
from app.models.phone_number import PhoneNumber
from app.schemas.flagged import FlaggedNumbersListResponse, FlaggedNumberResponse

router = APIRouter(prefix="/api/v1/flagged", tags=["Flagged"])


@router.get("", response_model=FlaggedNumbersListResponse)
def list_flagged_numbers(db: Session = Depends(get_db)) -> FlaggedNumbersListResponse:
    flagged_entries = (
        db.query(FlaggedNumber, PhoneNumber)
        .join(PhoneNumber, FlaggedNumber.phone_number_id == PhoneNumber.id)
        .filter(FlaggedNumber.active.is_(True))
        .all()
    )

    results = [
        FlaggedNumberResponse(
            phone_number=phone_number.phone_number,
            final_score=flagged.final_score,
            flag_reason=flagged.flag_reason,
            flagged_at=flagged.flagged_at,
        )
        for flagged, phone_number in flagged_entries
    ]

    return FlaggedNumbersListResponse(flagged_numbers=results)
