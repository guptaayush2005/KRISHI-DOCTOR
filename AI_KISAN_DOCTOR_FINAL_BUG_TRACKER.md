# AI KISAN DOCTOR — Final Consolidated Bug & Blocker Tracker (Post-Phase 2)

**Date:** `2026-12-28` | **Live Commit:** `19894ef` (Phase 1 live!) | **Local Unpushed Work:** Phase 2 hardening + Redesign + Voice + 17 langs + Alembic + Vitest + APK v2.0.0

## Fixed & Verified
| ID | Priority | Status | Evidence |
| --- | --- | --- | --- |
| `SEC-001` | `P1` | **FIXED & LIVE (`19894ef`)** | Private `/api/files/private/` + `/uploads` hardened (`403`/`401` verified live) |
| `SEC-002` | `P1` | **FIXED & LIVE (`19894ef`)** | Fail-closed JWT check verified on Render (`44`-char key) |
| `SEC-003` | `P1` | **FIXED & LIVE (`19894ef`)** | Bounded Redis-ready rate limiter verified live (`429` + `Retry-After: 56`) |
| `SEC-004` | `P2` | **FIXED & LIVE (`19894ef`)** | Expert min password `6 → 8` |
| `SEC-005` | `P2` | **FIXED & LIVE (`19894ef`)** | Vercel CSP (0 violations live) + Render HSTS |
| `SEC-006` | `P2` | **FIXED & LIVE (`19894ef`)** | NULL-`guest_id` anonymous scan access closed |
| `UI-001` | `P2` | **FIXED (P1 live + P2 local)** | Stale copy fixed across `InfoPages`, `TransparencyPage`, `translations.js`, `global_langs.js`, `index.html`; farmer-friendly 8-item nav & 3-mode diagnosis strip added |
| `OPS-001 (MIME bug)` | `P1` | **FIXED LOCALLY** | Caught & fixed explicit invalid MIME override (`text/html` on `.jpg`) in `storage_service.py` (`pytest 11/11`) |
| `QA-001 (Pytest + CI)` | `P1` | **FIXED (P1 live + P2 local)** | `11/11 pytest` + GitHub Actions CI #1 GREEN + Vitest added (`npm test` in CI) |
| `QA-002 (Vitest/RTL)` | `P1` | **FIXED LOCALLY** | Installed `vitest`, `@testing-library/react`, `@testing-library/jest-dom`, `jsdom` (`0` vulns); **`8/8 PASSED` (`290ms`)** |
| `DB-001 (Baseline)` | `P1` | **PARTIALLY FIXED (LOCAL DONE)** | Alembic `0001_baseline` (`45` tables, `172` indexes, `48` FKs) round-trip verified on disposable SQLite; **live TiDB `stamp` awaiting approval** |
| `MOB-001 (Debug APK)` | `P2` | **PARTIALLY FIXED (LOCAL DONE)** | Built `krishi-doctor-v2.0.0-debug.apk` (`13,241,848` bytes, no nested APK, `v1.0` untouched); **release signing & device QA pending** |
| `I18N-001 / VOICE-001` | `P2` | **FIXED LOCALLY** | Added Assamese (`as`) + Urdu (`ur` RTL) → `17` langs; provider-based `voiceService.js` + honest 17-language compatibility matrix |

## Open / Externally Blocked
| ID | Priority | Status | External Dependency / Next Step |
| --- | --- | --- | --- |
| `OPS-001 (R2/S3 Live)` | `P1` | **AWAITING CREDENTIALS** | Needs Cloudflare R2 account, 2 buckets, API token & Render env vars (`AI_KISAN_DOCTOR_STORAGE_SETUP.md`) |
| `DB-001 (Prod Stamp)` | `P2` | **AWAITING APPROVAL** | Run backup → `alembic check` → `alembic stamp 0001_baseline` on live TiDB |
| `QA-003 (Playwright)` | `P2` | **AWAITING BROWSER INSTALL** | Specs authored (`frontend/e2e/critical-flows.spec.js`); install `@playwright/test` + Chromium to execute |
| `AI-001` | `P2` | **AWAITING EXTERNAL TESTING** | Weakest `v3.0` PlantDoc classes (`Corn_Gray_leaf_spot`, `Tomato_Bacterial_spot`, `Potato_Early/Late_blight`) |
| `AI-002` | `P2` | **AWAITING EXTERNAL TESTING** | External field test sets for `pest_w3` & `nutrient_w4` (`promotion_gate=false` honestly) + `S, Zn, Cu` |
| `AI-003` | `P3` | **OPEN** | `v3_model_card.json` `val.per_class` contains `15` legacy rows; `PEST_TEMPERATURE` `0.95` vs card `0.8616` |
| `MOB-001 (Release/FCM)` | `P2` | **AWAITING CONFIG / DEVICE** | `google-services.json`, release keystore, physical Android WebView voice/camera test |
| `OPS-002` | `P2` | **OPTIONAL / AWAITING CONFIG** | `REDIS_URL` for multi-worker rate limiting & WS Pub/Sub |
| `OPS-003` | `P3` | **OPEN** | Reconnect Render GitHub webhook (`Auto-Deploy` lagged on `19894ef`) |
| `TD-001–003` | `P3` | **OPEN** | Remove unused `onnx_inference.py`, archive old weights out of Git, clean root prototype scripts |
| `A11Y-001` | `P3` | **OPEN** | Add `id`/`name` to `WeatherWidget.jsx` input; run axe/TalkBack audit |
