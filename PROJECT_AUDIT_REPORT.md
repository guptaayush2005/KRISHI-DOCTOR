# PROJECT_AUDIT_REPORT — AI KISAN DOCTOR (NEXTAAPX)

**Date:** `2026-12-28` | **Live Frontend:** `https://krishi-doctor-sigma.vercel.app` (`b74873a`) | **Live Backend:** `https://krishi-doctor-api-849y.onrender.com` (`cb0047f`) | **GitHub HEAD:** `31c1565`

## 1. Verified Repository Scale (Actual Inspection)
- **Frontend:** `30` page modules, `6` shared components, `10,883+` core LOC (`React 19.1.0`, `Vite 6.3.5`, `Capacitor 9.2.1`).
- **Backend:** `13,592+` LOC in `backend/app/*.py`, **`131` OpenAPI paths / `142` HTTP operations** *(after adding 3 new `/api/registry/*` endpoints)*.
- **Database:** `TiDB Cloud MySQL` (TLS, `utf8mb4`), **`45` SQLAlchemy tables**, `172` indexes, `48` foreign keys. Alembic `0001_baseline` round-trip verified on isolated SQLite.
- **AI Models:** `3` live INT8 ONNX models (`65` total classes, `128.2 MB` cumulative RSS, zero PyTorch in Docker).
- **Languages:** `17` (`14` Indian incl. Assamese `as` & Urdu `ur` RTL + `es`, `fr`, `ar` RTL).

## 2. Module Status Classification
| Area | Status | Notes |
| --- | --- | --- |
| Existing Auth / RBAC / Private Uploads / Rate Limit | **COMPLETED** | Live on Render & verified (`SEC-001`–`006`, `403`/`401`/`429`) |
| Dynamic Homepage Supported Crops (`19` crops) | **COMPLETED** | Fixed Wave-0 3-card hardcoding (`b74873a`) |
| Weather `429` Cache + Nominatim/wttr.in Fallback | **COMPLETED** | Live verified on `CHANDAULI` (`cb0047f`) |
| Universal Crop Support Registry (`/api/registry/*`) | **COMPLETED (LOCAL)** | Zero-migration 4-capability matrix over existing `77` catalog crops |
| Live Mandi Rates & Govt Schemes | **COMPLETED** | Agmarknet + verified govt directories live |
| Live Expert Network & Admin Panel | **PARTIALLY COMPLETED** | Workflows live; real onboarded experts & Razorpay live mode pending |
| Persistent R2/S3 Storage | **NEEDS EXTERNAL ACTION** | Adapter + tests + script done; awaiting real R2 credentials |
| Live TiDB Alembic Stamp | **NEEDS EXTERNAL ACTION** | Verified on isolated SQLite; awaiting snapshot backup + approval |
| Real-World Pest/Nutrient Field Validation | **BLOCKED** | Eval toolkit done; awaiting labelled field photos |
| Android Signed Release APK + FCM | **NEEDS EXTERNAL ACTION** | Debug `v2.0.0` + env signing config done; keystore/`google-services.json`/phone QA pending |
