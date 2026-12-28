# AI KISAN DOCTOR / KRISHI DOCTOR — Updated Bug Tracker (Post-Phase 1)

**Date:** `2026-12-28` | **Status:** Local fixes verified (`10/10 pytest`, `npm run build` PASS); **awaiting push/deploy approval**

## Fixed Locally in Phase 1 (`8` issues resolved!)
- **SEC-001** (`P1`): **FIXED LOCALLY** — Private `PRIVATE_UPLOAD_DIR` + authenticated `/api/files/private/{filename}` + hardened `/uploads/{filepath:path}` + `include_private` guard on `_serialize_expert`.
- **SEC-002** (`P1`): **FIXED LOCALLY** — `validate_jwt_secret()` fails closed in production (`>=32` chars, rejects dev placeholder).
- **SEC-003** (`P1`): **FIXED LOCALLY** — Bounded, TTL-evicting, Redis-ready `SlidingWindowRateLimiter` across ALL auth, upload, AI & RAG endpoints.
- **SEC-004** (`P2`): **FIXED LOCALLY** — Expert registration password minimum raised `6 → 8`.
- **SEC-005** (`P2`): **FIXED LOCALLY** — Added `CSP` in `frontend/vercel.json` + explicit `HSTS` in `backend/app/main.py`.
- **SEC-006** (`P2`): **FIXED LOCALLY** — Closed legacy NULL-`guest_id` anonymous scan access.
- **UI-001** (`P2`): **FIXED LOCALLY** — Updated `InfoPages.jsx` & `TransparencyPage.jsx` to match live 3-model `65`-class `15`-language stack.
- **QA-001** (`P1`): **PARTIALLY FIXED** — `pytest` suite (`10/10 PASSED`) + GitHub Actions CI created; Vitest/Playwright still pending.

## Remaining Open Issues (`12` items)
- **OPS-001** (`P1`, **AWAITING CONFIG**): Persistent Cloudflare R2 / S3 storage env vars not yet set on Render (code abstraction hardened!).
- **DB-001** (`P2`): Replace ad-hoc `_ensure_phase2_columns()` with **Alembic** migrations.
- **AI-001** (`P2`): Collect more `CC BY 4.0` real-field samples for weakest `v3.0` PlantDoc classes (`Corn_Gray_leaf_spot`, `Tomato_Bacterial_spot`, `Potato_Early/Late_blight`).
- **AI-002** (`P2`): Add cross-domain external field test sets for Wave 3 pests & Wave 4 nutrients + `S, Zn, Cu`.
- **AI-003** (`P2`): Tune necrotic-brown HSV tolerance on dark Mango canker leaves against a negative benchmark.
- **AI-004** (`P3`): Add semantic/BM25 retrieval & Hindi synonyms to RAG KB.
- **OPS-002** (`P2`): Set `REDIS_URL` for multi-worker rate limiting & WebSocket Pub/Sub when scaling past 1 instance.
- **OPS-003** (`P3`): Reconnect Render GitHub webhook or wire Deploy Hook.
- **TD-001** (`P3`): Remove unused `backend/app/onnx_inference.py`.
- **TD-002** (`P3`): Move archived `v2_effv2s_int8.onnx` / `crop_disease_model.pth` out of Git to R2/Releases.
- **TD-003** (`P3`): Clean up legacy root prototype scripts (`app.py`, `tomato.jpg`, `advice_engine.py`).
- **MOB-001** (`P3`): Rebuild Capacitor Android APK to bundle Waves 2–5 + Phase 1 UI copy updates.
