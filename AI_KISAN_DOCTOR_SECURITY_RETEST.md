# AI KISAN DOCTOR / KRISHI DOCTOR — Phase 1 Security Retest Evidence

**Date:** `2026-12-28` | **Test Runner:** `venv\Scripts\python.exe -m pytest -v backend/tests` (isolated temp SQLite + temp upload dir)

| Control | Issue ID | Test Performed | Actual Result | Status |
| --- | --- | --- | --- | --- |
| Private certificate isolation | `SEC-001` | `GET /uploads/testcert123.pdf` | `HTTP 403` | **PASS** |
| Private subfolder blocked | `SEC-001` | `GET /uploads/private/testcert123.pdf` | `HTTP 403` | **PASS** |
| Directory traversal blocked | `SEC-001` | `GET /uploads/../../etc/passwd` & `_safe_filename("../evil.jpg")` | `HTTP 400/403/404` & `ValueError` | **PASS** |
| Private endpoint auth required | `SEC-001` | `GET /api/files/private/testcert123.pdf` (no token) | `HTTP 401` | **PASS** |
| Private endpoint non-owner blocked | `SEC-001` | `GET /api/files/private/testcert123.pdf` (other farmer JWT) | `HTTP 403` | **PASS** |
| Private endpoint owner & admin allowed | `SEC-001` | `GET /api/files/private/testcert123.pdf` (owner expert / admin JWT) | `HTTP 200` | **PASS** |
| Public expert listing hides PII/certs | `SEC-001` | `GET /api/experts` | `certificate_url=None`, `phone=None` | **PASS** |
| Public image still served | `SEC-001` | `GET /uploads/publeaf123.jpg` | `HTTP 200` | **PASS** |
| Production JWT fails closed | `SEC-002` | `validate_jwt_secret("", True)`, short, placeholder | Raises `RuntimeError` | **PASS** |
| Strong JWT accepted | `SEC-002` | `validate_jwt_secret("a"*40, True)` | Accepted | **PASS** |
| Admin RBAC enforcement | RBAC | Unauth → `401`, farmer → `403`, admin → `200` | Exact match | **PASS** |
| Session revocation (`token_version`) | Auth | Bump `token_version`, call `GET /api/auth/me` | `HTTP 401` | **PASS** |
| Rate limiter AI/RAG coverage | `SEC-003` | `match_rule()` across `/api/scan/unified`, `/api/pests/scan`, `/api/nutrients/scan`, `/api/assistant/rag`, `/api/chat`, `/api/auth/login` | All matched | **PASS** |
| Rate limiter returns `429` + `Retry-After` | `SEC-003` | 12× `POST /api/contact` | `HTTP 429`, `Retry-After >= 1` | **PASS** |
| Bounded memory eviction | `SEC-003` | 300 distinct IPs with `max_buckets=120` | `bucket_count() <= 120` | **PASS** |
| Expert min password length | `SEC-004` | `POST /api/experts/register` with `"short"` | `HTTP 400` (`"8 characters"`) | **PASS** |
| Security headers (`HSTS`, `nosniff`, `DENY`, `Referrer-Policy`) | `SEC-005` | `GET /api/health` with `x-forwarded-proto: https` | All present | **PASS** |
| Legacy NULL-`guest_id` scan blocked | `SEC-006` | `GET /api/scans/{legacy_id}` anonymously | `HTTP 401/403` | **PASS** |
| Secret exposure scan | CI | `git grep` for `AIza...`, `rzp_live_...`, private key blocks | `SECRET_SCAN_CLEAN` (0 hits) | **PASS** |

> **Important Note:** Security tests above ran against the **modified local codebase**. Live Render (`acc1462`) does **NOT** yet include these Phase 1 fixes until explicitly approved for Git push & deploy.
