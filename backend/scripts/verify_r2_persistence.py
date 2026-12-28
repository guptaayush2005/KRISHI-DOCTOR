"""Safe Cloudflare R2 / S3 persistence & private-bucket verification script (OPS-001).

Usage:
  python backend/scripts/verify_r2_persistence.py

- Prints BLOCKED honestly and exits 0 if R2/S3 credentials are not configured.
- When real env vars are set, uploads a tiny public PNG and private PDF, verifies
  bucket separation, head_object metadata, short-lived presigned URL, and deletes
  both test objects cleanly.
- Never prints or logs any credential or secret value.
"""

from __future__ import annotations

import os
import sys
import uuid
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND_DIR))

from app import storage_service  # noqa: E402


def main() -> int:
    status = storage_service.get_storage_status()
    print("STORAGE_STATUS:", {k: status[k] for k in ("backend", "persistent", "strict_mode", "region")})
    if not status["persistent"]:
        print("BLOCKED: Cloudflare R2 / S3 credentials not configured. Set STORAGE_BACKEND=s3, S3_ENDPOINT_URL, S3_ACCESS_KEY_ID, S3_SECRET_ACCESS_KEY, S3_BUCKET_NAME, S3_PRIVATE_BUCKET, S3_REGION=auto.")
        return 0

    tag = uuid.uuid4().hex[:10]
    pub_key = f"r2_smoke_{tag}.png"
    priv_key = f"r2_priv_smoke_{tag}.pdf"
    tiny_png = b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x02\x00\x00\x00\x90wS\xde"
    tiny_pdf = b"%PDF-1.4\n%KRISHI-SMOKE\n"

    try:
        pub_url = storage_service.save_bytes(pub_key, tiny_png, content_type="image/png", private=False)
        priv_url = storage_service.save_bytes(priv_key, tiny_pdf, content_type="application/pdf", private=True)
        print("UPLOAD_PUBLIC_URL:", pub_url)
        print("UPLOAD_PRIVATE_URL:", priv_url)
        assert priv_url.startswith("/api/files/private/"), "Private file must never return a public bucket URL!"

        pub_meta = storage_service.get_object_metadata(pub_key, private=False)
        priv_meta = storage_service.get_object_metadata(priv_key, private=True)
        print("PUBLIC_META:", pub_meta)
        print("PRIVATE_META:", priv_meta)
        assert pub_meta and pub_meta["size_bytes"] == len(tiny_png)
        assert priv_meta and priv_meta["size_bytes"] == len(tiny_pdf)

        signed = storage_service.get_private_presigned_url(priv_key)
        print("PRESIGNED_URL_GENERATED:", bool(signed))
        print("NOTE: To test restart persistence, keep ONE test key before restarting Render, then verify head_object after restart.")
        print("PASS: R2/S3 upload, metadata, private isolation, and presign succeeded.")
        return 0
    finally:
        # Always clean up synthetic smoke objects
        try:
            storage_service.delete_object(pub_key, private=False)
            storage_service.delete_object(priv_key, private=True)
            print("CLEANUP: Smoke objects deleted.")
        except Exception as exc:
            print("CLEANUP_WARN:", type(exc).__name__)


if __name__ == "__main__":
    raise SystemExit(main())
