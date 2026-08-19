"""
Core API router.
Handles image classification (predict) and history management.
"""

import logging

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, status
from sqlalchemy.orm import Session

from app.dependencies import get_db, get_current_user
from app.models.user import User
from app.models.prediction import PredictionHistory
from app.schemas.prediction import PredictionResponse
from app.services.storage_service import StorageService
from app.ml import classifier

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["Classification"])

# Module-level storage service instance
storage = StorageService()

# Allowed MIME types for upload validation (FR-UPLOAD-01)
ALLOWED_MIME_TYPES = {"image/jpeg", "image/png", "image/webp"}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB


@router.post("/predict", response_model=PredictionResponse, status_code=status.HTTP_201_CREATED)
async def predict(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Upload an image and classify it as Dog or Cat.

    Pipeline:
        1. Validate file type and size.
        2. Upload to S3 (MinIO).
        3. Run ML inference.
        4. Save result to PredictionHistory.
        5. Return prediction to client.
    """
    # ── Step 0: Validate MIME type ───────────────────────
    if file.content_type not in ALLOWED_MIME_TYPES:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Invalid file type: {file.content_type}. Please upload a JPG, PNG, or WebP image.",
        )

    # ── Step 1: Read and validate file size ──────────────
    file_bytes = await file.read()
    if len(file_bytes) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Image must be under 10 MB.",
        )

    if len(file_bytes) == 0:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Uploaded file is empty.",
        )

    # ── Step 2: Upload to S3 ─────────────────────────────
    try:
        object_key = storage.upload_file(
            file_bytes=file_bytes,
            original_filename=file.filename or "image.jpg",
            content_type=file.content_type or "image/jpeg",
        )
        image_url = storage.get_public_url(object_key)
    except Exception as e:
        logger.error(f"S3 upload failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to upload image. Please try again.",
        )

    # ── Step 3: Run ML inference ─────────────────────────
    try:
        top_predictions = classifier.predict(file_bytes)
        primary = top_predictions[0]
    except Exception as e:
        logger.error(f"ML inference failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="We couldn't analyze this image. Please try again.",
        )

    # ── Step 4: Save to database ─────────────────────────
    prediction = PredictionHistory(
        user_id=current_user.id,
        image_url=image_url,
        predicted_breed=primary["breed"],
        species=primary["species"],
        confidence_score=primary["confidence"],
        top_predictions=top_predictions,
    )
    db.add(prediction)
    db.commit()
    db.refresh(prediction)

    logger.info(
        f"User {current_user.email} classified image as {primary['breed']} "
        f"({primary['confidence']}%) — saved as {prediction.id}"
    )

    # ── Step 5: Return result ────────────────────────────
    return PredictionResponse.model_validate(prediction)


@router.get("/history", response_model=list[PredictionResponse])
def get_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Return the authenticated user's classification history,
    ordered by most recent first (FR-HIST-02).
    """
    predictions = (
        db.query(PredictionHistory)
        .filter(PredictionHistory.user_id == current_user.id)
        .order_by(PredictionHistory.created_at.desc())
        .limit(50)
        .all()
    )
    return [PredictionResponse.model_validate(p) for p in predictions]


@router.delete("/history/{prediction_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_history_item(
    prediction_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Delete a specific history item.
    Enforces ownership — users can only delete their own items (FR-HIST-04).
    """
    prediction = (
        db.query(PredictionHistory)
        .filter(
            PredictionHistory.id == prediction_id,
            PredictionHistory.user_id == current_user.id,
        )
        .first()
    )

    if not prediction:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="History item not found",
        )

    db.delete(prediction)
    db.commit()
