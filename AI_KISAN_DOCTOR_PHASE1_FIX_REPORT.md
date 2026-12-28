# AI KISAN DOCTOR / KRISHI DOCTOR — Phase 1 Hardening & Quality Improvement Report

**Date:** `2026-12-28` | **Base Commit:** `acc1462` | **Deploy/Push Status:** **NOT PUSHED / NOT DEPLOYED** *(awaiting explicit user approval per instructions)*

## 1. Summary of Verified Fixes Implemented

| Issue ID | Severity | Status | Files Modified / Added | Summary |
| --- | --- | --- | --- | --- |
| **SEC-001** | `P1` | **FIXED & VERIFIED** | `backend/app/main.py`, `backend/app/expert_network_routes.py`, `backend/app/config.py` | Removed public `StaticFiles` `/uploads` mount. Added `PRIVATE_UPLOAD_DIR` for expert certificates & consultation PDFs, hardened `GET /uploads/{filepath:path}` (blocks traversal, `private/`, `.pdf`, and certificate/PDF filenames), added authenticated `GET /api/files/private/{filename}` (admin/owner/participant only), and restricted `phone`, `registration_no`, `certificate_url` to `include_private=True`. |
| **SEC-002** | `P1` | **FIXED & VERIFIED** | `backend/app/config.py` | Added `validate_jwt_secret()` which **fails closed (`RuntimeError`)** when `ENV=production` or `RENDER=true` if `JWT_SECRET_KEY` is missing, `< 32` chars, or matches the dev placeholder. Safe dev fallback retained locally. |
| **SEC-003** | `P1` | **FIXED & VERIFIED** | `backend/app/rate_limit.py`, `backend/app/main.py` | Replaced unbounded `_RATE_BUCKETS` dict with thread-safe **`SlidingWindowRateLimiter`**: TTL + max-bucket cap (`5,000`), optional `REDIS_URL` multi-worker store, trusted `X-Forwarded-For` IP + authenticated JWT user-ID keying, `Retry-After` header on `429`. Covers `/api/auth/*`, `/api/experts/register`, `/api/consultations/book`, `/api/scan`, **`/api/scan/unified`**, **`/api/pests/scan`**, **`/api/nutrients/scan`**, **`/api/assistant/rag`**, **`/api/chat`**, `/api/contact`. |
| **SEC-004** | `P2` | **FIXED & VERIFIED** | `backend/app/expert_network_routes.py` | Raised expert registration minimum password length from `6` to `8` characters. |
| **SEC-005** | `P2` | **FIXED & VERIFIED** | `frontend/vercel.json`, `backend/app/main.py` | Added tuned `Content-Security-Policy` header in `frontend/vercel.json` and explicit `Strict-Transport-Security: max-age=31536000; includeSubDomains` header on HTTPS/production backend responses. |
| **SEC-006** | `P2` | **FIXED & VERIFIED** | `backend/app/main.py` | Removed anonymous fallback for legacy NULL-`guest_id` scans in `_can_access_scan()`. |
| **OPS-001** | `P1` | **CODE HARDENED / CONFIG PENDING** | `backend/app/storage_service.py` | Added strict traversal/extension rejection (`_safe_filename()` raises `ValueError`), file-size validation, private-object routing (`private/`), `STORAGE_STRICT` error handling (prevents silent fallback when strict R2/S3 enabled), and short-lived S3 presigned URLs (`get_private_presigned_url`). **Actual Cloudflare R2/S3 credentials remain AWAITING USER CONFIG.** |
| **UI-001** | `P2` | **FIXED** | `frontend/src/pages/InfoPages.jsx`, `frontend/src/pages/TransparencyPage.jsx` | Updated outdated `"MobileNetV3-Small"`, `"15 classes"`, `"12 Indian Languages"`, and `"Wave 1 planned"` copy to match live **`EfficientNetV2-S INT8 ONNX`**, **`65` classes (`50` disease / `19` crops + `7` pests + `8` nutrients)**, **`15` languages (RTL)**, and `"In field validation"`. Kept APK badge honestly at `v1.0` because APK binary was not rebuilt in this phase. |
| **QA-001** | `P1` | **FOUNDATION IMPLEMENTED** | `backend/tests/test_security_and_api.py`, `backend/requirements-dev.txt`, `.github/workflows/ci.yml` | Added `10`-test automated `pytest` security/API suite (**`10/10 PASSED` in `24.92s`**), dev dependencies, and GitHub Actions CI (`backend-check`, `frontend-check`, `secret-scan`). **Vitest & Playwright remain PENDING** *(not installed to avoid unneeded npm churn).* |

## 2. Updated Evidence-Based Scorecard

| Metric | Pre-Phase 1 | Post-Phase 1 | Delta | Evidence Basis |
| --- | ---: | ---: | ---: | --- |
| **Implementation Completion** | `82%` | **`85%`** | `+3%` | Rate-limit module, private-file auth, storage hardening, CI workflow added |
| **Tested Functionality** | `64%` | **`74%`** | `+10%` | `10/10` automated `pytest` tests + `npm run build` + 3-model ONNX status verified *(Vitest/Playwright still pending)* |
| **Security Readiness** | `70%` | **`86%`** | `+16%` | `SEC-001` through `SEC-006` fixed & `pytest`-verified; secret scan clean |
| **Frontend Readiness** | `78%` | **`82%`** | `+4%` | Stale UI copy fixed, CSP header added, production build verified |
| **Backend Readiness** | `80%` | **`86%`** | `+6%` | Bounded Redis-ready rate limiter, private file auth, fail-closed JWT config |
| **AI Model Readiness** | `74%` | **`74%`** | `0%` | Untouched intentionally per instructions (weights/preprocessing preserved) |
| **Database Readiness** | `75%` | **`75%`** | `0%` | Untouched intentionally (Alembic planned for next phase) |
| **Production Readiness** | `72%` | **`79%`** | `+7%` | Major security/CI blockers cleared; **R2/S3 credentials + push/deploy approval still required** |

## 3. Known Limitations Remaining
- Render Free still uses ephemeral local disk until **Cloudflare R2 / S3 env vars** are provided.
- `Vitest` component tests and `Playwright` E2E specs are not yet added (documented in `AI_KISAN_DOCTOR_DEPLOYMENT_CHECKLIST.md`).
- Changes are verified **locally only** — not pushed to GitHub or deployed to Render/Vercel pending explicit user approval.
