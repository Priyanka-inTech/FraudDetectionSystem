from pydantic import BaseModel, Field


class AIPredictionRequest(BaseModel):
    transcript: str = Field(..., min_length=1)


class AIPredictionResponse(BaseModel):
    prediction: str
    fraud_probability: float
    legitimate_probability: float
    risk_level: str
