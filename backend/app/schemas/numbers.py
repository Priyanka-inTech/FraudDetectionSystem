from typing import Optional

from pydantic import BaseModel


class NumberVerificationResponse(BaseModel):
    phone_number: str
    verified: bool
    organization_name: Optional[str] = None
    category: Optional[str] = None
    status: str
