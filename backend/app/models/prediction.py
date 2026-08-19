"""
PredictionHistory ORM model.
"""

import uuid
from datetime import datetime, timezone
from sqlalchemy import String, Float, DateTime, ForeignKey, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class PredictionHistory(Base):
    """Stores each classification result for a user."""

    __tablename__ = "prediction_history"

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )
    user_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    image_url: Mapped[str] = mapped_column(String(1024), nullable=False)
    
    # Primary Prediction
    predicted_breed: Mapped[str] = mapped_column(String(100), nullable=False)
    species: Mapped[str] = mapped_column(String(10), nullable=False)  # "Dog" or "Cat"
    confidence_score: Mapped[float] = mapped_column(Float, nullable=False)
    
    # JSON of top 3 predictions: [{"breed": "...", "confidence": 95.0, "species": "..."}]
    top_predictions: Mapped[list[dict]] = mapped_column(JSON, nullable=False)
    
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
    )

    # Relationship back to user
    user: Mapped["User"] = relationship("User", back_populates="predictions")

    def __repr__(self) -> str:
        return f"<Prediction {self.predicted_class} ({self.confidence_score:.1f}%)>"
