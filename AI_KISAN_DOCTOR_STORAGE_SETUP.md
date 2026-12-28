# AI KISAN DOCTOR — Persistent Cloud Storage Setup Guide (`OPS-001`)

**Status:** **CODE COMPLETE & TESTED LOCALLY** | **Production Activation:** **AWAITING CREDENTIALS** *(zero fake credentials invented)*

## 1. Implemented Storage Hardening (`backend/app/storage_service.py`)
- Dual-backend adapter: `local` (default dev) and `s3` (Cloudflare R2, AWS S3, Supabase Storage, MinIO).
- Supports **`S3_BUCKET_NAME`** (preferred) with backward-compatible fallback to `S3_BUCKET`.
- Supports **`S3_REGION`** (defaults to **`auto`** for Cloudflare R2).
- **Strict filename validation (`_safe_filename`):** loudly rejects `..`, `/`, `\`, and non-allowlisted extensions (`ValueError`).
- **Explicit MIME validation (`_validate_content_type`):** rejects mismatched/unsafe explicit `content_type` values like `text/html` on a `.jpg` filename (`ValueError`). *(Bug caught & fixed by `pytest` in Phase 2!)*
- **Private object isolation:** `private=True` routes expert certificates & consultation PDFs to `private/` (or dedicated `S3_PRIVATE_BUCKET`) and returns authenticated `/api/files/private/{filename}` URLs — never public bucket URLs.
- **Short-lived presigned URLs:** `get_private_presigned_url()` defaults to `300s`.
- **Safe deletion & metadata helpers:** `delete_object()` and `get_object_metadata()` added and verified locally.
- **Failure handling:** `STORAGE_STRICT=true` raises `RuntimeError` rather than silently falling back to ephemeral disk.
- Optional S3 dependency isolated in `backend/requirements-storage.txt` (`boto3>=1.35.0`).

## 2. Cloudflare R2 Production Setup Steps
1. Create **two** buckets in Cloudflare R2:
   - `krishi-doctor-public` (for crop leaf scan thumbnails if desired; public read via custom domain only).
   - `krishi-doctor-private` (**PUBLIC ACCESS OFF** — for expert certificates & private PDFs).
2. Create an R2 API Token with **Object Read & Write** scoped strictly to those two buckets.
3. Install `boto3` in the production container (`pip install -r backend/requirements-storage.txt`).
4. Set these Render environment variables (never commit values to Git):
   ```env
   STORAGE_BACKEND=s3
   STORAGE_STRICT=true
   S3_ENDPOINT_URL=https://<cloudflare-account-id>.r2.cloudflarestorage.com
   S3_ACCESS_KEY_ID=<your-r2-access-key-id>
   S3_SECRET_ACCESS_KEY=<your-r2-secret-access-key>
   S3_BUCKET_NAME=krishi-doctor-public
   S3_PRIVATE_BUCKET=krishi-doctor-private
   S3_REGION=auto
   S3_PUBLIC_BASE_URL=https://media.yourdomain.com
   S3_PRESIGN_EXPIRES_SECONDS=300
   ```
5. Verify with `GET /api/health` / storage status (`persistent: true`, `backend: "s3"`), upload one test crop image + one private PDF, restart Render, and confirm both remain retrievable (and private PDF returns `401` unauthenticated).

## 3. Verified Local Test Results
- `test_ops001_storage_service_validation_and_private_isolation`: **PASSED** (`pytest`) — traversal rejected, `.php` rejected, `text/html` MIME on `.jpg` rejected, private PDF isolated under `PRIVATE_UPLOAD_DIR`, metadata read verified, delete verified.
- Live R2/S3 upload test: **BLOCKED (Awaiting Cloudflare R2 credentials & bucket).**
