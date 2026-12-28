# PRODUCTION_INFRASTRUCTURE_REPORT — Hosting, DB, Storage & Security

**Date:** `2026-12-28`

| Component | Status | Details |
| --- | --- | --- |
| Vercel Frontend | **COMPLETED** | Live (`b74873a`), CSP active, HSTS preload, `0` runtime/CSP errors |
| Render Backend (Free Docker `512 MB`) | **COMPLETED** | Live (`cb0047f`), `3×` ONNX (`128.2 MB` RSS), health check `200 OK`; *webhook lags occasionally* |
| Security Hardening (`SEC-001`–`006` + MIME + Weather) | **COMPLETED** | Private `/api/files/private/`, fail-closed JWT (`44`-char key), bounded rate limiter, sanitized errors, clean secret scan |
| TiDB Cloud MySQL + Alembic `0001_baseline` | **PARTIALLY COMPLETED** | TLS DB live (`45` tables, `172` indexes, `48` FKs); isolated SQLite round-trip passed; **live `alembic stamp` NEEDS EXTERNAL ACTION** (backup + approval) |
| Cloudflare R2 / S3 Persistent Storage | **NEEDS EXTERNAL ACTION** | Adapter + bucket separation test + `verify_r2_persistence.py` complete; awaiting real R2 credentials |
| Redis Multi-Worker Rate Limit / WS PubSub | **NEEDS EXTERNAL ACTION** | Optional `REDIS_URL` supported; not needed on single Render Free worker |
| Android Signed Release APK + FCM | **NEEDS EXTERNAL ACTION** | Debug `v2.0.0` + env-var `signingConfigs.release` complete; keystore, `google-services.json` & phone QA pending |
