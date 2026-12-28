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

from .config import MAX_UPLOAD_BYTES, PRIVATE_UPLOAD_DIR, UPLOAD_DIR

logger = logging.getLogger("krishi_doctor.storage")

STORAGE_BACKEND = os.getenv("STORAGE_BACKEND", "local").strip().lower()
STORAGE_STRICT = os.getenv("STORAGE_STRICT", "false").strip().lower() in {"1", "true", "yes"}
S3_ENDPOINT_URL = os.getenv("S3_ENDPOINT_URL", "").strip() or None
S3_BUCKET = os.getenv("S3_BUCKET", "").strip() or None
S3_PRIVATE_BUCKET = os.getenv("S3_PRIVATE_BUCKET", "").strip() or S3_BUCKET
S3_PUBLIC_BASE_URL = os.getenv("S3_PUBLIC_BASE_URL", "").strip().rstrip("/")
S3_PRESIGN_EXPIRES_SECONDS = int(os.getenv("S3_PRESIGN_EXPIRES_SECONDS", "300"))
ALLOWED_STORAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".pdf", ".webm", ".ogg", ".mp3", ".m4a", ".wav"}


def _safe_filename(key: str) -> str:
    """Reject directory traversal attempts and unsafe file extensions loudly."""
    raw = (key or "").strip()
    if not raw or ".." in raw or "/" in raw or "\\" in raw:
        raise ValueError("Invalid storage filename (path traversal rejected).")
    cleaned = Path(raw).name.strip()
    if not cleaned or cleaned in {".", ".."} or cleaned != raw:
        raise ValueError("Invalid storage filename.")
    ext = Path(cleaned).suffix.lower()
    if ext not in ALLOWED_STORAGE_EXTS:
        raise ValueError(f"Unsupported storage file extension '{ext or 'none'}'.")
    return cleaned


def _s3_client():
    import boto3  # optional dependency

    return boto3.client(
        "s3",
        endpoint_url=S3_ENDPOINT_URL,
        aws_access_key_id=os.getenv("S3_ACCESS_KEY_ID"),
        aws_secret_access_key=os.getenv("S3_SECRET_ACCESS_KEY"),
    )


def _is_s3_ready() -> bool:
    return bool(
        STORAGE_BACKEND == "s3"
        and S3_BUCKET
        and os.getenv("S3_ACCESS_KEY_ID")
        and os.getenv("S3_SECRET_ACCESS_KEY")
    )


def get_storage_status() -> dict:
    s3_configured = _is_s3_ready()
    return {
        "backend": "s3" if s3_configured else "local",
        "bucket": S3_BUCKET if s3_configured else None,
        "private_bucket": S3_PRIVATE_BUCKET if s3_configured else None,
        "strict_mode": STORAGE_STRICT,
        "persistent": s3_configured,
        "note": (
            "Persistent S3-compatible object storage active."
            if s3_configured
            else "Local filesystem storage active (development/Render ephemeral disk). Configure Cloudflare R2/S3 env vars for permanent media persistence."
        ),
    }


def save_bytes(
    key: str,
    data: bytes,
    content_type: str = "image/jpeg",
    private: bool = False,
) -> str:
    """Validate and persist bytes (public or private) and return a safe URL path."""
    if not data:
        raise ValueError("Cannot store empty file.")
    if len(data) > MAX_UPLOAD_BYTES:
        raise ValueError(f"File exceeds {MAX_UPLOAD_BYTES // (1024 * 1024)} MB limit.")

    safe_name = _safe_filename(key)
    obj_key = f"private/{safe_name}" if private else safe_name

    if _is_s3_ready():
        bucket = S3_PRIVATE_BUCKET if private else S3_BUCKET
        try:
            client = _s3_client()
            client.put_object(Bucket=bucket, Key=obj_key, Body=data, ContentType=content_type)
            if private:
                return f"/api/files/private/{safe_name}"
            if S3_PUBLIC_BASE_URL:
                return f"{S3_PUBLIC_BASE_URL}/{safe_name}"
            return f"/uploads/{safe_name}"
        except Exception as exc:
            logger.error("S3 upload failed for key=%s: %s", safe_name, type(exc).__name__)
            if STORAGE_STRICT:
                raise RuntimeError("Persistent storage upload failed.") from exc

    base_dir = Path(PRIVATE_UPLOAD_DIR if private else UPLOAD_DIR).resolve()
    base_dir.mkdir(parents=True, exist_ok=True)
    out_path = (base_dir / safe_name).resolve()
    out_path.relative_to(base_dir)  # guarantees containment against traversal
    out_path.write_bytes(data)
    return f"/api/files/private/{safe_name}" if private else f"/uploads/{safe_name}"


def get_private_presigned_url(filename: str) -> Optional[str]:
    """Generate a short-lived signed URL when private files live on S3/R2."""
    if not _is_s3_ready():
        return None
    safe_name = _safe_filename(filename)
    try:
        client = _s3_client()
        return client.generate_presigned_url(
            "get_object",
            Params={"Bucket": S3_PRIVATE_BUCKET, "Key": f"private/{safe_name}"},
            ExpiresIn=S3_PRESIGN_EXPIRES_SECONDS,
        )
    except Exception as exc:
        logger.error("Failed to generate presigned URL: %s", type(exc).__name__)
        return None


def public_url(filename: str) -> Optional[str]:
    if not filename:
        return None
    if filename.startswith("http://") or filename.startswith("https://"):
        return filename
    safe_name = Path(filename).name
    if _is_s3_ready() and S3_PUBLIC_BASE_URL:
        return f"{S3_PUBLIC_BASE_URL}/{safe_name}"
    return f"/uploads/{safe_name}"
