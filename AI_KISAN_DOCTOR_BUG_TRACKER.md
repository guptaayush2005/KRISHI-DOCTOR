# AI KISAN DOCTOR / KRISHI DOCTOR — Verified Bug, Security & Technical Debt Tracker

**Audit Date:** `2026-12-28` | **Commit:** `acc1462` | **Mode:** Audit-Only (NO fixes applied yet)

## Summary Counts
- **Total Issues Identified:** `20`
- **Critical (`P0`):** `0` *(no active RCE, SQLi, or leaked secret found in Git/live)*
- **High (`P1`):** `5`
- **Medium (`P2`):** `9`
- **Low (`P3`):** `6`

---

## High-Priority Issues (`P1` — Fix Before Commercial Launch)

| ID | Category | File Path / Component | Evidence | Impact | Recommended Fix |
| --- | --- | --- | --- | --- | --- |
| **SEC-001** | Security (Broken Access Control / Sensitive Exposure) | `backend/app/main.py:222`, `backend/app/expert_network_routes.py:257` | `app.mount("/uploads", StaticFiles(directory=str(UPLOAD_DIR)))` serves ALL uploaded files unauthenticated from one flat folder, including expert certificates. | Any leaked/guessed URL exposes private farmer photos, expert certificates, or consultation documents without JWT verification. | Store private certificates & chat docs outside public `/uploads` (separate private R2/S3 bucket or authenticated `/api/files/{id}` endpoint checking owner/admin role). |
| **OPS-001** | Infrastructure (Data Loss) | `backend/app/storage_service.py`, Render Free config | Render Free runs with `STORAGE_BACKEND=local` on an **ephemeral filesystem**. | Every container restart or redeploy permanently deletes uploaded scan photos, certificates, and chat attachments referenced in TiDB Cloud MySQL. | Configure **Cloudflare R2 (`$0` egress)** or AWS S3 env vars (`STORAGE_BACKEND=s3`) on Render and migrate historical references if needed. |
| **SEC-002** | Security (Auth Config) | `backend/app/config.py:12`, `backend/app/main.py:127` | Hardcoded dev fallback `JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "krishi-doctor-dev-secret-change-in-production-2026")` only logs a warning if `ENV=production`. | If `JWT_SECRET_KEY` is accidentally unset in a new deployment, forged JWTs can be signed with the public repo string. | Fail closed (`raise RuntimeError(...)`) at startup when `ENV=production` and `JWT_SECRET_KEY` is unset or matches the dev placeholder. |
| **SEC-003** | Security (DoS / Cost Abuse) | `backend/app/main.py:150-180` | `_check_rate_limit()` covers `/api/auth/`, `/api/experts/register`, `/api/consultations/book`, `/api/scan`, `/api/contact` — **misses** `/api/scan/unified`, `/api/pests/scan`, `/api/nutrients/scan`, `/api/assistant/rag`, `/api/chat`. Also `_RATE_BUCKETS` has no TTL cleanup/cap and uses `request.client.host` directly. | Unauthenticated attackers can flood heavy 3-model ONNX CPU scans or burn Gemini 2.5 Flash quota; unique IPs leak RAM on `512 MB` Render Free. | Add rate limits to all AI/RAG endpoints, parse trusted `X-Forwarded-For` behind Render/Cloudflare, add periodic bucket eviction/max-size cap (or move to Redis). |
| **QA-001** | Testing / Reliability | Repository root (only `test_image.py`) | Zero automated `pytest` backend tests, zero `Vitest` frontend tests, zero GitHub Actions CI workflow. | Regressions (like class-index shifting, RAG lookup bugs, or `not_plant` false rejections) can slip straight into production unnoticed. | Add GitHub Actions CI running `pytest` (auth, RBAC, upload validation, ONNX inference, RAG), `npm run build`, and basic Playwright smoke tests. |

---

## Medium-Priority Issues (`P2`)

| ID | Category | File Path / Component | Evidence | Impact | Recommended Fix |
| --- | --- | --- | --- | --- | --- |
| **SEC-004** | Security (Weak Auth Policy) | `backend/app/expert_network_routes.py:249` | `if len(password) < 6:` allows 6-character expert passwords. | Experts handle farmer advice & private chats; short passwords increase brute-force risk. | Raise minimum password length to `8+` characters across farmer and expert registration. |
| **SEC-005** | Security (Headers) | `vercel.json`, `backend/app/main.py:184-187` | Neither Vercel nor Render sends a `Content-Security-Policy` (`CSP`) header; Render origin does not explicitly set `Strict-Transport-Security`. | Reduced defense-in-depth against potential XSS/injection. | Add tuned `Content-Security-Policy` header in `vercel.json` and `HSTS` in `main.py` middleware. |
| **SEC-006** | Security (Legacy Guest IDOR) | `backend/app/main.py:234-240` | `_can_access_scan()` returns `user is None` for legacy guest scans where `scan.guest_id` is `NULL`. | Anonymous callers could read pre-Phase-2 legacy guest scans by guessing integer IDs. | Backfill or expire NULL `guest_id` anonymous scans, or require matching signed guest token. |
| **DB-001** | Database / Migrations | `backend/app/database.py:72-135` | Schema evolution uses ad-hoc `_ensure_phase2_columns()` with `ALTER TABLE` f-strings (hardcoded tuples, safe from SQLi) instead of Alembic. | Cannot cleanly version, modify types/indexes, or roll back schema migrations across environments. | Introduce **Alembic** migrations and replace startup `ALTER TABLE` blocks with versioned migration scripts. |
| **AI-001** | AI Generalization | `model/v3_model_card.json` | Real-world cross-domain `PlantDoc` accuracy is **`68.22%` FP32 / `67.37%` INT8** (vs `99.01%` PlantVillage). Weakest: `Corn_Gray_leaf_spot` (`n=4`), `Tomato_Bacterial_spot` (`n=9`), `Potato_Early/Late_blight` (`n=8`). | Field farmers on unseen phone cameras/lighting see more uncertainty than lab metrics imply. | Collect additional verified `CC BY 4.0` real-field samples for weakest classes & evaluate Top-3 accuracy in `04_calibrate_and_evaluate.py`. |
| **AI-002** | AI Evaluation Gap | `model/wave3_pest_model_card.json`, `model/wave4_nutrient_model_card.json` | No independent cross-domain `field_test` sets for Wave 3 pests (`93.54%` INT8 within-dataset) or Wave 4 nutrients (`82.66%` INT8 coffee-only `CoLeaf v2`, no `healthy` class). | Cross-species nutrient screening (e.g., rice/wheat/tomato) and unseen field pest accuracy are **unverified**. | Acquire multi-crop nutrient (`Maize 34gb2gr7p2`, `Pepper dh5cpvn48j`, `Banana 7vpdrbdkd4`) and external pest field test images. |
| **AI-003** | AI Usability Edge Case | `backend/app/ml_service.py` | Dark/heavily necrotic leaves (`Mango_Bacterial_canker`, `green=0.124`) can occasionally trigger `not_plant` (`insufficient_foliage`). | Real diseased dark leaves sometimes prompt users to retake photo. | Tune necrotic-brown HSV tissue allowance using a dedicated negative-set benchmark (keeping screenshots/selfies rejected). |
| **UI-001** | Frontend Stale Copy | `frontend/src/pages/InfoPages.jsx:22-24,165`, `FruitsVegetablesPage.jsx:74`, `HomePage.jsx:329` | Hardcoded `"MobileNetV3-Small"`, `"15 PlantVillage classes"`, `"12 Indian Languages"`, `"Wave 1 planned"`, and APK badge `"v1.0"`. | Misleads users and reviewers about live **`50c/19 crops + 7 pests + 8 nutrients + 15 languages`** capabilities. | Drive counts dynamically from `/api/health` + `/api/transparency/models`, update copy to current live specs. |
| **OPS-002** | Scalability | `backend/app/ws_manager.py`, Render Free `WEB_CONCURRENCY=1` | In-memory WebSocket connection registry and synchronous CPU ONNX TTA calls inside FastAPI handlers. | Breaks horizontally if scaled past 1 worker; concurrent `/api/scan/unified` requests could spike CPU latency or RAM on `512 MB` Free tier. | Add Redis Pub/Sub for WebSocket multi-instance scaling and offload heavy ONNX batch calls to a threadpool/worker limit (`Semaphore`). |

---

## Low-Priority Issues & Technical Debt (`P3`)

| ID | Category | File Path / Component | Evidence | Impact | Recommended Fix |
| --- | --- | --- | --- | --- | --- |
| **TD-001** | Dead Code | `backend/app/onnx_inference.py` | `0` imports anywhere in `backend/` or `frontend/` (replaced by `ml_service.py` built-in ORT). | Confuses maintainers. | Delete or integrate cleanly as shared utility module. |
| **TD-002** | Repo Bloat | `model/v2_effv2s_int8.onnx` (`20.09 MB`), `model/crop_disease_model.pth` (`6.27 MB`) | Old weights stored directly in Git alongside active `v3`, `wave3`, `wave4` (`~88 MB` total in `model/`). | Slow clones and heavier Docker image layers. | Move archived models to R2/S3 or GitHub Releases (keep rollback tags documented). |
| **TD-003** | Dirty Workspace / Legacy Root Files | `backend/uploads/.gitkeep` (modified), `KRISHI_DOCTOR_COMPLETE_PROJECT_REPORT.pdf` (untracked), `app.py`, `tomato.jpg`, `advice_engine.py` | Root prototype files & untracked PDF sit alongside production `backend/`/`frontend/`. | Cluttered repo structure. | Archive legacy prototype scripts or document clearly; commit/ignore PDF intentionally. |
| **MOB-001** | Android APK Freshness | `frontend/public/downloads/krishi-doctor.apk` (`13,292,994` bytes) | Built before Waves 2–5 UI updates (`PestScannerPage`, `NutrientsPage`, `UnifiedScannerPage`, `AssistantPage`). | Users installing APK see older bundled web UI (even though backend APIs are live). | Rebuild Capacitor APK after fixing stale copy (`UI-001`), keeping APK temporarily outside `public/downloads/` during `cap copy`. |
| **AI-004** | RAG Retrieval Quality | `backend/app/wave45_routes.py:240-310` | Token-overlap keyword matching (no semantic vector embeddings); `assistant_service.py` lacks citations. | Synonyms / typos / pure Hindi paraphrases can miss relevant KB entries. | Add lightweight embedding index or hybrid BM25 + Hindi synonym table; unify `/api/chat` and `/api/assistant/rag`. |
| **OPS-003** | Render Auto-Deploy Lag | Render service `srv-dcmfng6i0phs738cfh40` | Multiple pushes (`1fba32b`, `1463f8d`, `15adea9`, `2f82339`, `a5a5e5e`, `17ca8dc`, `a21a8f4`, `8d4319b`, `adc7d67`, `acc1462`) required manual deploy triggers despite `Auto-Deploy: On Commit`. | Risk of forgetting to deploy after a Git push. | Reconnect GitHub webhook in Render Settings or add a Render Deploy Hook secret to GitHub Actions after CI passes. |
