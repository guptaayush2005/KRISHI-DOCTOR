# AI KISAN DOCTOR / KRISHI DOCTOR — Automated Test Report

**Date:** `2026-12-28`

## 1. Backend `pytest` Suite (`backend/tests/test_security_and_api.py`)
- **Command:** `venv\Scripts\python.exe -m pytest -v backend/tests`
- **Python / Pytest:** `Python 3.14.6`, `pytest 9.2.0`
- **Result:** **`10 passed, 0 failed, 2 deprecation warnings in 24.92s`**

| Test Name | Result |
| --- | --- |
| `test_health_and_security_headers` | **PASSED** |
| `test_sec002_jwt_secret_fails_closed_in_production` | **PASSED** |
| `test_rbac_admin_and_token_revocation` | **PASSED** |
| `test_sec001_private_certificate_and_traversal_protection` | **PASSED** |
| `test_sec003_rate_limiter_coverage_and_bounded_memory` | **PASSED** |
| `test_sec004_expert_password_min_8_chars` | **PASSED** |
| `test_sec006_legacy_null_guest_scan_blocked` | **PASSED** |
| `test_ops001_storage_service_validation_and_private_isolation` | **PASSED** |
| `test_public_upload_serves_valid_public_image_only` | **PASSED** |
| `test_all_three_onnx_model_artifacts_present` | **PASSED** |

## 2. Frontend Production Build
- **Command:** `cd frontend; npm run build`
- **Result:** **`PASSED`** (`vite v6.4.6`, `2,119` modules transformed, `44.80s`, zero errors)

## 3. GitHub Actions CI Workflow (`.github/workflows/ci.yml`)
- **Status:** Created locally (**NOT executed on GitHub yet** because Git push is awaiting approval).
- **Jobs:** `backend-check` (`compileall`, `ruff`, `pytest`), `frontend-check` (`npm ci`, `npm run build`), `secret-scan` (`git grep`).

## 4. Not Executed / Pending Test Layers (Honest Disclosure)
- **Vitest + React Testing Library:** **NOT INSTALLED / PENDING** (not added yet to avoid unapproved `package.json` dependency churn).
- **Playwright E2E Journeys:** **NOT INSTALLED / PENDING**.
- **Redis multi-worker rate limit integration test:** **BLOCKED** (requires `REDIS_URL` instance).
- **Cloudflare R2 / S3 live upload test:** **BLOCKED** (requires R2/S3 credentials).
- **Load / concurrent stress test on Render Free `512 MB` RAM:** **NOT EXECUTED** (avoided against live service).
