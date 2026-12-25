"""Cloud-ready image & model artifact storage adapter.

Supports local disk (default development/current hosting) and S3-compatible
object storage (Cloudflare R2, AWS S3, Supabase Storage) when configured via
environment variables:
  STORAGE_BACKEND=local|s3
  S3_ENDPOINT_URL, S3_BUCKET, S3_ACCESS_KEY_ID, S3_SECRET_ACCESS_KEY, S3_PUBLIC_BASE_URL
"""

import logging
import os
from pathlib import Path
from typing import Optional

from .config import UPLOAD_DIR

logger = logging.getLogger("krishi_doctor.storage")

STORAGE_BACKEND = os.getenv("STORAGE_BACKEND", "local").strip().lower()
S3_ENDPOINT_URL = os.getenv("S3_ENDPOINT_URL", "").strip() or None
S3_BUCKET = os.getenv("S3_BUCKET", "").strip() or None
S3_PUBLIC_BASE_URL = os.getenv("S3_PUBLIC_BASE_URL", "").strip().rstrip("/")


def get_storage_status() -> dict:
    s3_configured = bool(
        STORAGE_BACKEND == "s3"
        and S3_BUCKET
        and os.getenv("S3_ACCESS_KEY_ID")
        and os.getenv("S3_SECRET_ACCESS_KEY")
    )
    return {
        "backend": "s3" if s3_configured else "local",
        "bucket": S3_BUCKET if s3_configured else None,
        "persistent": s3_configured,
        "note": (
            "Persistent S3-compatible object storage active."
            if s3_configured
            else "Local filesystem storage active (development/Render ephemeral disk). Configure Cloudflare R2/S3 env vars for permanent media persistence."
        ),
    }


def save_bytes(key: str, data: bytes, content_type: str = "image/jpeg") -> str:
    """Persist bytes and return public or relative URL path."""
    if STORAGE_BACKEND == "s3" and S3_BUCKET:
        try:
            import boto3  # optional dependency

            client = boto3.client(
                "s3",
                endpoint_url=S3_ENDPOINT_URL,
                aws_access_key_id=os.getenv("S3_ACCESS_KEY_ID"),
                aws_secret_access_key=os.getenv("S3_SECRET_ACCESS_KEY"),
            )
            client.put_object(Bucket=S3_BUCKET, Key=key, Body=data, ContentType=content_type)
            if S3_PUBLIC_BASE_URL:
                return f"{S3_PUBLIC_BASE_URL}/{key}"
            return f"s3://{S3_BUCKET}/{key}"
        except Exception as exc:
            logger.warning("S3 upload failed, falling back to local storage: %s", exc)

    out_path = Path(UPLOAD_DIR) / Path(key).name
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(data)
    return f"/uploads/{out_path.name}"


def public_url(filename: str) -> Optional[str]:
    if not filename:
        return None
    if filename.startswith("http://") or filename.startswith("https://"):
        return filename
    if STORAGE_BACKEND == "s3" and S3_PUBLIC_BASE_URL:
        return f"{S3_PUBLIC_BASE_URL}/{filename}"
    return f"/uploads/{filename}"
