"""
S3-compatible object storage service (MinIO for local development).
Handles file uploads and presigned URL generation.
"""

import uuid
import logging
from io import BytesIO

import boto3
from botocore.exceptions import ClientError

from app.config import settings

logger = logging.getLogger(__name__)


class StorageService:
    """Manages file uploads to S3-compatible storage (MinIO)."""

    def __init__(self) -> None:
        self.client = boto3.client(
            "s3",
            endpoint_url=settings.S3_ENDPOINT_URL,
            aws_access_key_id=settings.S3_ACCESS_KEY,
            aws_secret_access_key=settings.S3_SECRET_KEY,
            region_name="us-east-1",  # Required by boto3, arbitrary for MinIO
        )
        self.bucket_name = settings.S3_BUCKET_NAME

    def ensure_bucket_exists(self) -> None:
        """Create the bucket if it doesn't already exist."""
        try:
            self.client.head_bucket(Bucket=self.bucket_name)
            logger.info(f"Bucket '{self.bucket_name}' already exists.")
        except ClientError:
            logger.info(f"Creating bucket '{self.bucket_name}'...")
            self.client.create_bucket(Bucket=self.bucket_name)
            # Set public read policy so images are accessible via direct URL
            policy = {
                "Version": "2012-10-17",
                "Statement": [
                    {
                        "Effect": "Allow",
                        "Principal": {"AWS": "*"},
                        "Action": ["s3:GetObject"],
                        "Resource": [f"arn:aws:s3:::{self.bucket_name}/*"],
                    }
                ],
            }
            import json
            self.client.put_bucket_policy(
                Bucket=self.bucket_name,
                Policy=json.dumps(policy),
            )
            logger.info(f"Bucket '{self.bucket_name}' created with public read policy.")

    def upload_file(
        self,
        file_bytes: bytes,
        original_filename: str,
        content_type: str = "image/jpeg",
    ) -> str:
        """
        Upload a file to S3 and return its object key.

        The file is stored with a randomised name to prevent collisions
        and path-traversal attacks (NFR-SEC-04).

        Args:
            file_bytes: Raw file content.
            original_filename: Original name (used only for extension).
            content_type: MIME type.

        Returns:
            The S3 object key (e.g., "uploads/abcd1234.jpg").
        """
        # Extract extension from original filename
        ext = original_filename.rsplit(".", 1)[-1].lower() if "." in original_filename else "jpg"
        # Generate a unique filename
        unique_name = f"{uuid.uuid4().hex}.{ext}"
        object_key = f"uploads/{unique_name}"

        self.client.put_object(
            Bucket=self.bucket_name,
            Key=object_key,
            Body=BytesIO(file_bytes),
            ContentType=content_type,
        )
        logger.info(f"Uploaded file to s3://{self.bucket_name}/{object_key}")
        return object_key

    def get_public_url(self, object_key: str) -> str:
        """
        Build the direct public URL for an object.
        Works with MinIO when the bucket has a public read policy.
        """
        return f"{settings.S3_ENDPOINT_URL}/{self.bucket_name}/{object_key}"

    def get_presigned_url(self, object_key: str, expires_in: int = 3600) -> str:
        """
        Generate a presigned URL for temporary access to a private object.

        Args:
            object_key: The S3 key.
            expires_in: URL validity in seconds (default 1 hour).

        Returns:
            A presigned URL string.
        """
        return self.client.generate_presigned_url(
            "get_object",
            Params={"Bucket": self.bucket_name, "Key": object_key},
            ExpiresIn=expires_in,
        )
