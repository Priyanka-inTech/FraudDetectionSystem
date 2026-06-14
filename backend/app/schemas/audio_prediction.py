from pydantic import BaseModel


class AudioPredictionResponse(BaseModel):
    transcript: str
    prediction: str
    fraud_probability: float
    legitimate_probability: float
    risk_level: str