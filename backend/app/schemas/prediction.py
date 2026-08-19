"""
Pydantic schemas for prediction endpoints.
"""

from datetime import datetime
from pydantic import BaseModel


class TopPrediction(BaseModel):
    breed: str
    species: str
    confidence: float

class PredictionResponse(BaseModel):
    """Single prediction result returned to the client."""
    id: str
    image_url: str
    predicted_breed: str
    species: str
    confidence_score: float
    top_predictions: list[TopPrediction]
    created_at: datetime

    model_config = {"from_attributes": True}
