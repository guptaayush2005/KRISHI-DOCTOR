# AI KISAN DOCTOR / KRISHI DOCTOR — Phase 1 Hardening Deployment Checklist

**Status:** Verified locally (`10/10 pytest`, `npm run build` PASS, 3 ONNX models unchanged). **DO NOT deploy until you explicitly approve.**

## 1. Pre-Deploy Render Environment Check (`srv-dcmfng6i0phs738cfh40`)
- [ ] Confirm **`JWT_SECRET_KEY`** on Render is **`>= 32` random characters** (and NOT the dev placeholder) — otherwise **SEC-002 fail-closed check will intentionally block startup**!
- [ ] Confirm **`GEMINI_API_KEY`** + **`GEMINI_MODEL=gemini-2.5-flash`** remain set.
- [ ] *(Recommended for persistence — `OPS-001`):* Configure **Cloudflare R2** (`$0` egress):
  ```env
  STORAGE_BACKEND=s3
  STORAGE_STRICT=true
  S3_ENDPOINT_URL=https://<account-id>.r2.cloudflarestorage.com
  S3_BUCKET=krishi-doctor-public
  S3_PRIVATE_BUCKET=krishi-doctor-private
  S3_ACCESS_KEY_ID=<your-r2-key-id>
  S3_SECRET_ACCESS_KEY=<your-r2-secret>
  S3_PUBLIC_BASE_URL=https://media.yourdomain.com
  ```
- [ ] *(Optional for multi-worker scaling — `SEC-003` / `OPS-002`):* Set `REDIS_URL=rediss://...` (e.g., Upstash free tier).

## 2. Pre-Push Local Verification
- [x] `venv\Scripts\python.exe -m pytest -v backend/tests` → **`10 passed`**
- [x] `cd frontend && npm run build` → **`PASSED`**
- [x] Secret scan (`git grep`) → **`SECRET_SCAN_CLEAN`**
- [ ] User explicitly approves `git push origin main` and Render/Vercel deploy.

## 3. Post-Deploy Live Smoke Checks
1. `GET /api/health` → `200 OK`, `database_healthy: true`, `gemini_assistant_configured: true`, `v3.0-effv2s-int8-50c` (`50c`).
2. `GET /uploads/anything.pdf` → **`403`**; `GET /uploads/private/x.jpg` → **`403`**.
3. `GET /api/files/private/test.pdf` (no auth) → **`401`**.
4. `GET /api/experts` → verify `certificate_url` and `phone` are **`null`**.
5. Rapidly POST `/api/contact` (>10 in 60s) → **`429`** with **`Retry-After`**.
6. Load `https://krishi-doctor-sigma.vercel.app/about` → verify **EfficientNetV2-S INT8 (ONNX)**, **65 classes**, **15 languages**.
7. Verify zero console CSP violations on Vercel (`Home`, `Scan`, `Weather`, `Nearby Stores`, `Assistant`).
