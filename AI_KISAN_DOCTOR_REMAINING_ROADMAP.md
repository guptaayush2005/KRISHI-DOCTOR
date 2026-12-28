# AI KISAN DOCTOR / KRISHI DOCTOR — Remaining Production Roadmap (Phases 1–8)

**Created:** `2026-12-28` | **Baseline Commit:** `acc1462` | **Status:** Audit Complete — Ready for Prioritized Execution

---

## PHASE 1: Critical Security Fixes (`P1`)
- **Tasks:**
  1. Separate private uploads (expert certificates, consultation attachments) from public `/uploads` mount (`SEC-001`) using authenticated `/api/files/{id}` endpoint or private S3/R2 bucket with signed URLs.
  2. Fail closed at startup when `ENV=production` and `JWT_SECRET_KEY` is missing or equals the dev fallback (`SEC-002`).
  3. Expand rate limiting to `/api/scan/unified`, `/api/pests/scan`, `/api/nutrients/scan`, `/api/assistant/rag`, `/api/chat`; parse trusted proxy `X-Forwarded-For`; add TTL/max-size eviction on `_RATE_BUCKETS` (`SEC-003`).
  4. Increase expert minimum password length from `6` to `8+` (`SEC-004`).
  5. Add `Content-Security-Policy` header in `vercel.json` + explicit `HSTS` on backend (`SEC-005`).
- **Dependencies:** None (can start immediately).
- **Expected Outcome:** Closes all `P1` security exposures and DoS/quota-abuse paths.
- **Target Files:** `backend/app/main.py`, `backend/app/config.py`, `backend/app/expert_network_routes.py`, `backend/app/storage_service.py`, `vercel.json`.

---

## PHASE 2: Critical Persistence & Functional Fixes (`P1` / `P2`)
- **Tasks:**
  1. Configure **Cloudflare R2 (`$0` egress)** or AWS S3 (`OPS-001`) on Render so uploaded scan images & documents persist permanently across redeploys.
  2. Close legacy NULL-`guest_id` anonymous scan access (`SEC-006`).
  3. Remove/archive unused `backend/app/onnx_inference.py` (`TD-001`).
  4. Fix Render GitHub webhook or wire a GitHub Actions Deploy Hook (`OPS-003`).
- **Dependencies:** User creates Cloudflare R2 bucket & pastes env vars into Render.
- **Expected Outcome:** Zero upload data loss on redeploys; predictable CI/CD deploys.
- **Target Files:** `backend/app/storage_service.py`, `backend/app/main.py`, `backend/app/onnx_inference.py`.

---

## PHASE 3: AI Model Improvements (`P2`)
- **Tasks:**
  1. Add **Top-3 accuracy** & **per-class confusion matrix JSON** export to `ml_pipeline/04_calibrate_and_evaluate.py`.
  2. Expand real-field `CC BY 4.0` images for weakest `v3.0` PlantDoc classes (`Corn_Gray_leaf_spot`, `Tomato_Bacterial_spot`, `Potato_Early/Late_blight`) (`AI-001`).
  3. Add independent **cross-domain test sets** for Wave 3 pests & Wave 4 nutrients (`AI-002`), and acquire `S`, `Zn`, `Cu` + multi-crop nutrient datasets (`Maize 34gb2gr7p2`, `Pepper dh5cpvn48j`, `Banana 7vpdrbdkd4`).
  4. Benchmark & tune dark/necrotic leaf `not_plant` threshold (`AI-003`) against a dedicated negative set (selfies, screenshots, walls, fruits, utensils).
  5. Train YOLO pest bounding-box detector on a commercial-licensed bbox dataset (do NOT use academic-only `Pest24`/`IP102`).
- **Dependencies:** Verified `CC BY 4.0` datasets; RTX 3050 / Colab T4 GPU.
- **Expected Outcome:** Stronger real-farm accuracy, verified cross-domain metrics, and fewer false `not_plant` prompts on severe lesions.
- **Target Files:** `ml_pipeline/03_train.py`, `ml_pipeline/04_calibrate_and_evaluate.py`, `backend/app/ml_service.py`, `backend/app/wave23_seed.py`, `backend/app/wave45_seed.py`.

---

## PHASE 4: Backend & Database Improvements (`P2` / `P3`)
- **Tasks:**
  1. Introduce **Alembic** migrations replacing `_ensure_phase2_columns()` (`DB-001`).
  2. Add automated TiDB Cloud MySQL backup export check + restore drill documentation.
  3. Add Redis-backed rate limiting & WebSocket Pub/Sub (`OPS-002`) before scaling past `1` backend instance.
  4. Upgrade RAG retrieval with hybrid semantic embeddings / Hindi synonym mapping & unify `/api/chat` citations (`AI-004`).
- **Dependencies:** Phase 1 & 2 complete; optional Redis host (e.g., Upstash free tier).
- **Expected Outcome:** Versioned reversible DB schema, horizontal scalability, and higher RAG recall in regional Indian languages.
- **Target Files:** `backend/alembic/`, `backend/app/database.py`, `backend/app/ws_manager.py`, `backend/app/wave45_routes.py`, `backend/app/assistant_service.py`.

---

## PHASE 5: Frontend, UI/UX & Android APK Refresh (`P2` / `P3`)
- **Tasks:**
  1. Replace stale copy (`MobileNetV3-Small`, `15 classes`, `12 languages`, `Wave 1 planned`, APK badge `v1.0`) with live dynamic API counts (`UI-001`).
  2. Rebuild Capacitor **Android APK** (`MOB-001`) so bundled web pages include all Wave 2–5 upgrades; optionally configure Firebase `google-services.json` for native FCM push notifications.
  3. Verify RTL Arabic layout & Indic script font rendering across all `34` routes at `360px`–`1920px`.
  4. Add explicit DPDP/GDPR account & data deletion workflow UI if not already present.
- **Dependencies:** Phases 1–2 for final API contract.
- **Expected Outcome:** 100% consistent website + APK matching live `v3.0` + `Wave 3` + `Wave 4` + `Wave 5` capabilities.
- **Target Files:** `frontend/src/pages/InfoPages.jsx`, `frontend/src/pages/FruitsVegetablesPage.jsx`, `frontend/src/pages/HomePage.jsx`, `frontend/android/`.

---

## PHASE 6: Performance Optimization (`P2` / `P3`)
- **Tasks:**
  1. Add concurrency semaphore (`asyncio.Semaphore(2)`) around `/api/scan/unified` so bursts queue cleanly without spiking Render Free `512 MB` RAM.
  2. Measure live Render container peak RSS under 5–10 concurrent scans; upgrade to **Hugging Face Spaces Docker (`16 GB` free)** or **Render Standard (`2 GB`)** when daily active traffic grows.
  3. Move archived model weights (`v2`, `crop_disease_model.pth`) out of Git to R2/Releases (`TD-002`) to shrink Docker builds & repo clone size.
- **Dependencies:** Load test harness (Phase 7).
- **Expected Outcome:** Predictable p95 latency and zero OOM crashes under concurrent farmer uploads.
- **Target Files:** `backend/app/wave45_routes.py`, `backend/app/ml_service.py`, `Dockerfile`.

---

## PHASE 7: Automated Testing & CI/CD (`P1`)
- **Tasks:**
  1. Add `backend/tests/` (`pytest`): auth, RBAC, `token_version` revocation, rate limits, file upload validation, ONNX inference across all 3 models, `not_plant` rejection, RAG citation checks.
  2. Add `frontend/` (`Vitest` + `Playwright`) smoke tests covering critical routes + `360×800` overflow check.
  3. Add `.github/workflows/ci.yml` running backend tests + `npm run build` on every PR/push.
  4. Run two-session end-to-end WebSocket chat + admin suspension test.
- **Dependencies:** Phase 1 fixes landed.
- **Expected Outcome:** Every future change automatically verified before deploy (`QA-001`).
- **Target Files:** `backend/tests/`, `frontend/src/__tests__/`, `.github/workflows/ci.yml`.

---

## PHASE 8: Final Production Launch Preparation
- **Tasks:**
  1. Configure remaining optional integrations when business-ready: **Google Sign-In (`GOOGLE_CLIENT_ID`)**, **Firebase FCM (`google-services.json`)**, **Email/OTP provider**, and **Razorpay Live** (strictly after KYC & legal compliance!).
  2. Clean up workspace legacy files (`TD-003`), verify `README.md` matches live architecture (`v3.0` + `Wave 3` + `Wave 4` + `Wave 5` + Gemini 2.5 Flash).
  3. Enable uptime monitoring + error alerting (e.g., UptimeRobot on `/api/health` to prevent Render Free idle sleep if desired, plus Sentry for exceptions).
- **Dependencies:** Phases 1–7 complete.
- **Expected Outcome:** Hardened, monitored, commercially launch-ready AgriTech platform.
