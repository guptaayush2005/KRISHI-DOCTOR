# AI KISAN DOCTOR / KRISHI DOCTOR (`NEXTAAPX`) — Complete Exhaustive Technical Audit Report

**Audit Date:** `2026-12-28`  
**Audit Type:** **Audit-Only** (Zero existing source files modified, zero database writes, zero deployments, zero Git pushes)  
**Repository Commit Audited:** `acc1462` (`main`)  
**Live Backend:** `https://krishi-doctor-api-849y.onrender.com` (Render Free Docker, `512 MB` RAM, `$0/mo`)  
**Live Frontend:** `https://krishi-doctor-sigma.vercel.app` (Vercel)  
**Database:** TiDB Cloud MySQL (`database_healthy: true`)

---

## A. Executive Summary

AI KISAN DOCTOR (`KRISHI DOCTOR`, parent company `NEXTAAPX`) is a substantial, actively deployed full-stack AgriTech platform (**`24,736` LOC** across `backend/app/` `13,111` Python lines + `frontend/src/` `11,625` JS/JSX/CSS lines), featuring **`126` OpenAPI endpoints**, **`45` SQLAlchemy database tables**, **`34` React routes**, **`15` configured languages**, a **Capacitor Android APK**, and **3 genuinely trained `EfficientNetV2-S INT8 ONNX` AI models** running simultaneously on Render Free (**`65` live AI classes** across crop diseases, insect pests, and nutrient deficiencies) plus **live Gemini 2.5 Flash RAG synthesis**.

**Critical Context vs. Prompt Baseline:** The audit brief referenced an earlier `77 MB v2.0` (`13 crops / 27 classes`) milestone. Actual repo & live inspection shows the platform has **progressed further**:
- Live Disease Model: **`v3.0-effv2s-int8-50c`** (`20.11 MB` INT8 ONNX, **`50` classes / `19` crops**, quantized from `77.07 MB` FP32).
- Live Pest Model: **`wave3-pests-effv2s-int8-7c`** (`20.06 MB` INT8 ONNX, **`7` insect species**).
- Live Nutrient Model: **`wave4-nutrients-effv2s-int8-8c`** (`20.06 MB` INT8 ONNX, **`8` nutrient deficiencies**).
- Live LLM Synthesis: **`rag_gemini_gemini-2.5-flash`** + **`gemini`** (using official `google-genai` SDK + `x-goog-api-key`).

**Honest Production Readiness Verdict:** **Beta / Early Pilot Ready (`72%` Production Readiness)** — NOT yet enterprise/high-scale production ready because of: (1) ephemeral local file storage on Render Free (uploads wipe on redeploy), (2) publicly mounted `/uploads` static directory (including expert certificates), (3) missing automated pytest/Vitest CI test suites & formal Alembic migrations, (4) missing rate limits on several heavy AI/RAG endpoints + unbounded in-memory rate-limit dict, (5) cross-domain field generalization gaps (`67.37%` INT8 on PlantDoc; no cross-domain field pest/nutrient test sets), and (6) unconfigured optional services (`Google Sign-In`, `Firebase FCM`, `Razorpay` intentionally skipped, `Email/OTP`).

---

## B. Overall Project Completion & Transparent Scoring Methodology

**Methodology:** Each score is weighted by verified **working + live/artifact-confirmed** capabilities divided by total scope defined in repository documentation & user requirements up to Wave 5. Implementation completion is scored separately from tested functionality and production readiness.

| Metric | Score | Justification |
| --- | ---: | --- |
| **1. Actual Implementation Completion** | **82%** | All core platform modules + 3 real ONNX AI models (`65` classes) + live Gemini 2.5 Flash RAG + 15 languages + Android APK + admin/expert/farmer portals exist and run live. Deductions: `55/74` global crops, `10/17` pests + YOLO bbox, `3/11` nutrients (`S, Zn, Cu`), unconfigured R2/Firebase/Google OAuth/Email. |
| **2. Tested Functionality** | **64%** | Live API smoke tests verified `/api/health`, `/api/transparency/models`, `/api/pests/*`, `/api/nutrients/*`, `/api/scan/unified`, `/api/assistant/rag`, `/api/chat`, unauthenticated `401` on admin, CORS, Vercel headers, and real-image inference across all 3 models. **Deduction:** Only `1` ad-hoc test script (`test_image.py`) in repo; no automated pytest/Vitest/Playwright regression suite; WebSocket multi-user/offline Android/full expert-farmer paid flows **NOT re-tested in this audit**. |
| **3. Frontend Readiness** | **78%** | `34` routes, responsive mobile-first design, `15` languages (`hi..or` + `es, fr, ar` RTL), live integrations. Deductions: stale copy in `InfoPages.jsx`, `FruitsVegetablesPage.jsx`, `HomePage.jsx` APK badge (`v1.0` predates Waves 2–5), no automated E2E/unit tests. |
| **4. Backend Readiness** | **80%** | `126` OpenAPI paths, clean FastAPI modular routers, zero top-level PyTorch overhead (`~187.5 MB` triple-model ORT RSS), official `google-genai` SDK, CORS allowlist, security headers. Deductions: incomplete rate limiting, unbounded `_RATE_BUCKETS`, unused `onnx_inference.py`, in-memory `ws_manager.py`, no async task queue. |
| **5. AI Model Readiness** | **74%** | Genuine `CC0 + CC BY 4.0` datasets, MD5 dedupe (`1,926` + `543` + `33` dupes removed), temperature scaling, INT8 verified (`<1.5%` quantization drop). Deductions: `67.37%` INT8 cross-domain PlantDoc, **no cross-domain test sets** for Wave 3 pests & Wave 4 nutrients, Wave 4 is coffee-only (`CoLeaf v2`) with no `healthy` class, YOLO bbox unbuilt, dark-leaf false `not_plant` edge case on severe Mango canker. |
| **6. Database Readiness** | **75%** | TiDB Cloud MySQL connected over TLS (`database_healthy: true`), `45` structured ORM tables, `pool_pre_ping`, `pool_recycle=1800`, idempotent seeds. Deductions: ad-hoc `_ensure_phase2_columns()` instead of Alembic migrations, no automated scheduled backup verification in repo, unverified index query plans under load. |
| **7. Security Readiness** | **70%** | Bcrypt password hashing, JWT `token_version` revocation, RBAC (`require_admin`, `require_expert`), live `401` on `/api/admin/*`, `nosniff`/`DENY`/HSTS on Vercel, no hardcoded secrets found, parameterized ORM queries. Deductions: **public `/uploads` static mount** exposing certificates/attachments, `JWT_SECRET_KEY` dev fallback fails open, 6-char expert password min, missing CSP header, missing rate limits on `/api/scan/unified`, `/api/pests/scan`, `/api/nutrients/scan`, `/api/assistant/rag`, `/api/chat`. |
| **8. Production Readiness** | **72%** | Works live today at `$0/mo` with real traffic & AI predictions, **blocked for large-scale commercial launch** until P1 security/storage/testing fixes (R2/S3 persistent uploads, authenticated file downloads, rate-limit hardening, automated CI tests, Alembic, cross-domain field evals) are completed. |

---

## C. Wave-Wise Completion Audit (Waves 1–5)

| Wave | Scope (from repo docs/artifacts) | Implemented & Live | Partial / Missing | Status |
| --- | --- | --- | --- | --- |
| **Wave 1** | Expand beyond `v1.0` `15c/3 crops`, real-field dataset integration (`PlantDoc`), `EfficientNetV2-S` GPU pipeline, model versioning & transparency | `ml_pipeline/` (`01`–`07`), `PlantDoc CC BY 4.0` (`2,578` imgs), `effv2s_15c` (`99.78%` PV / `25.45%` PD), `plantdoc_effv2s_27c` (`71.19%` PD), `v2.0` (`30c/13 crops`, `99.44%` PV / `68.64%` PD FP32, `68.22%` INT8), canonical label alignment bug fixed, `/api/transparency/models` live | Wheat/Cotton/Chilli/Brinjal/Onion commercial raw leaf datasets not yet trained; `Plant Pathology 2021` excluded (license); Onion `COLD` excluded after audit showed bulb storage images | **COMPLETE (core) / PARTIAL (crop wishlist)** |
| **Wave 2** | Fruits & additional vegetables (`CC BY 4.0`), expand disease model | Downloaded official Mendeley `CC BY 4.0` (`MultiFruit-6D`, `Rice`, `Banana 2026`), `1,926` MD5 dupes removed, trained & deployed **`v3.0-effv2s-int8-50c`** (`50` classes / **`19` crops**: `+Rice, Banana, Mango, Citrus, Guava, Papaya, Apple Black Rot`), `99.01%` PV / `94.33%` INT8 W2+PD / `67.37%` INT8 PlantDoc, `disease_kb_v3.py` Hindi/English/regional profiles | Additional planned fruits/veg (Watermelon, Pineapple, Coconut, Litchi, Cauliflower, Cabbage, Okra, Brinjal, Onion, etc.) remain `coming_soon` (`55/74` global crops untrained); `FruitsVegetablesPage.jsx:74` still displays stale `"Wave 1 planned"` | **IMPLEMENTED (Phase 2A live; broader catalog pending)** |
| **Wave 3** | Agricultural pest classification & YOLO bounding-box detection | Downloaded `CC BY 4.0` `s62zm6djd2` + `ysk546n9np` (raw only, `tomato_agu(1000)` excluded), `543` cross-dataset MD5 dupes removed, trained & deployed **`wave3-pests-effv2s-int8-7c`** (`7` pests: `aphids, bollworms, caterpillars, fruit_flies, spider_mites, thrips, whiteflies`), `94.90%` FP32 / `93.54%` INT8, `/api/pests/scan` & `PestCatalog` live (`7` trained / `10` soon) | **YOLO object detection** (`pest_yolo_detector_ready: false`) not trained (`IP102`/`Pest24` excluded due to academic-only licensing); `10` pests (`fall_armyworm, stem_borers, leaf_miners, mealybugs, cutworms, grasshoppers, locusts, beetles, scale_insects, leafhoppers`) remain `coming_soon`; no independent cross-domain pest test set | **IMPLEMENTED (Classification live; YOLO & 10 pests pending)** |
| **Wave 4** | AI nutrient deficiency detection (`11` plant nutrients) | Downloaded `CoLeaf v2 CC BY 4.0` (`brfgw46wzb`), `33` MD5 dupes removed, trained & deployed **`wave4-nutrients-effv2s-int8-8c`** (`8` nutrients: `B, Ca, Fe, Mg, Mn, N, P, K`), `84.97%` FP32 / `82.66%` INT8, `T=1.1223`, live `/api/nutrients/scan` (`5/5` probes passed after white-paper fix), `NutrientCatalog` (`8` trained / `3` soon) | **`S, Zn, Cu`** remain `coming_soon`; **`healthy` class dropped** (only `6` unique imgs in `CoLeaf`); **coffee-only training domain** (not cross-species validated on Indian crops like wheat/rice/tomato/potato) | **IMPLEMENTED (8/11 screening live; 3 nutrients & multi-crop pending)** |
| **Wave 5** | Unified Global AI Scanner + Grounded RAG AI Farmer Assistant (`15` languages) | **`POST /api/scan/unified`** runs all **3 live ONNX models (`65` classes)** in 1 call; **`POST /api/assistant/rag`** fixed disease-KB lookup bug, retrieves **`9` traceable sources** across all 4 KB layers; **live `gemini-2.5-flash`** verified via official `google-genai` SDK (`rag_gemini_gemini-2.5-flash` + `/api/chat` `gemini`); `15` languages incl. `es/fr/ar` RTL + voice locales | `assistant_service.py` does not return structured citations (only `/api/assistant/rag` does); no vector DB embeddings (keyword token overlap retrieval); voice quality depends on browser/OS speech voices for regional Indic languages | **COMPLETE & LIVE** |

---

## D. Frontend Audit Summary
- **Files:** `46` source files in `frontend/src/` (`11,625` LOC), `34` routes in `App.jsx`, React `19.1`, Vite `6.3.5`, React Router `7.6`, Capacitor `9.2`.
- **Strengths:** Clean mobile-first layout, `vercel.json` SPA rewrites + APK download MIME headers + `HSTS`/`nosniff`/`DENY`, Capacitor Android bridge (`mobile.js`), `15` languages incl. Arabic RTL.
- **Confirmed Gaps:**
  - `frontend/src/pages/InfoPages.jsx:22-24, 165` — stale text: `"MobileNetV3-Small"`, `"15 PlantVillage classes across Tomato, Potato, and Bell Pepper"`, `"12 Indian Languages"`.
  - `frontend/src/pages/FruitsVegetablesPage.jsx:74` — stale label: `"Wave 1 planned"`.
  - `frontend/src/pages/HomePage.jsx:329` — APK badge reads `v1.0` (`13,292,994` bytes APK on disk predates Waves 2–5 UI updates; backend updates work remotely, but `PestScannerPage`, `NutrientsPage`, `UnifiedScannerPage`, `AssistantPage` web bundles inside the APK are older).
  - No Vitest/Jest/Playwright automated tests in `frontend/`.
  - Live browser visual verification across all `34` routes in `acc1462`: **NOT TESTED** in this audit pass.

---

## E. Backend & API Audit Summary
- **Size:** `13,111` Python LOC in `backend/app/`, **`126` OpenAPI paths** verified live on Render.
- **Strengths:** Clean separation across modular routers (`main.py`, `phase3_routes.py`, `phase6_routes.py`, `expert_network_routes.py`, `paid_consult_routes.py`, `mandi_and_schemes_routes.py`, `nearby_stores_routes.py`, `catalog_routes.py`, `wave23_routes.py`, `wave45_routes.py`); no top-level `torch` imports; global `500` exception handler hides stack traces and logs to `SystemLog`.
- **Confirmed Gaps:**
  - `backend/app/onnx_inference.py` — **dead/unused module** (`0` imports anywhere).
  - `backend/app/main.py:170-180` — rate limiting misses `/api/scan/unified`, `/api/pests/scan`, `/api/nutrients/scan`, `/api/assistant/rag`, `/api/chat`.
  - `backend/app/main.py:150-162` — `_RATE_BUCKETS` is unbounded in-memory (no LRU/TTL eviction, single-worker only) and keys on `request.client.host` rather than validated proxy headers behind Render/Cloudflare.
  - `backend/app/main.py:222` — `app.mount("/uploads", StaticFiles(...))` serves all uploaded files publicly without auth.
  - `backend/app/ws_manager.py` — in-memory WebSocket state (breaks if scaled past `WEB_CONCURRENCY=1`).
  - `backend/app/main.py:239` — legacy guest scan fallback (`return user is None` if `scan.guest_id` is NULL).

---

## F. AI/ML Model Audit Summary

### Verified Active Artifacts (`model/` + `model/*_model_card.json`)

| Model Artifact | Architecture | Disk Size | Input / Norm | Classes | Temp (`T`) | FP32 Val Top-1 | Macro F1 | ECE | Cross-Domain Field Top-1 |
| --- | --- | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `v3_effv2s_int8.onnx` *(LIVE)* | `EfficientNetV2-S` INT8 | `20.11 MB` | `224×224` RGB ImageNet | `50` (`19` crops) | `1.08` *(field override; PV `0.6763`)* | `99.01%` (PV) / `94.58%` (W2+PD) | `99.01%` (PV) | `0.0045` (PV) / `0.0399` (W2+PD) | **`68.22%`** FP32 / **`67.37%`** INT8 (`PlantDoc 236`) |
| `wave3_pests_int8.onnx` *(LIVE)* | `EfficientNetV2-S` INT8 | `20.06 MB` | `224×224` RGB ImageNet | `7` pests | `0.95` *(card `0.8616`)* | `94.90%` (`294` val) | `93.41%` | `0.0205` | **NOT VERIFIED** *(no external pest test set)* |
| `wave4_nutrients_int8.onnx` *(LIVE)* | `EfficientNetV2-S` INT8 | `20.06 MB` | `224×224` RGB ImageNet | `8` nutrients | `1.1223` | `84.97%` (`173` val) | `82.33%` | `0.0729` | **NOT VERIFIED** *(coffee-only `CoLeaf v2`)* |
| `v2_effv2s_int8.onnx` *(Legacy kept)* | `EfficientNetV2-S` INT8 | `20.09 MB` | `224×224` RGB ImageNet | `30` (`13` crops) | `0.6103` | `99.44%` (PV) | `99.41%` | `0.0038` | `68.64%` FP32 / `68.22%` INT8 |
| `crop_disease_model.pth` *(Rollback)* | `MobileNetV3-Small` FP32 | `5.98 MB` | `224×224` RGB ImageNet | `15` (`3` crops) | Uncalibrated | `93.78%` (PV) | `93.37%` | — | Not evaluated |

**Dataset Licensing & Leakage Check:**
- All active models use strictly verified **`CC0 1.0` (`PlantVillage`) + `CC BY 4.0` (`PlantDoc`, `MultiFruit-6D`, `Rice fwcj7stb8r`, `Banana cm8zf62kzh`, `s62zm6djd2`, `ysk546n9np`, `CoLeaf v2 brfgw46wzb`)**.
- Pre-augmented folders stripped (`tomato_agu(1000)` excluded); **MD5 deduplication** removed `1,926` (Wave 2) + `543` (Wave 3) + `33` (Wave 4) duplicates.
- Excluded non-commercial/academic datasets: `MangoLeafBD` (`CC BY-NC`), `IP102`, `Pest24`, `Plant Pathology 2021`.
- **Key AI Limitations:**
  - `Top-3 accuracy` is **NOT recorded** in `04_calibrate_and_evaluate.py` model cards (`NOT VERIFIED`).
  - No explicit Out-of-Distribution (OOD) / open-set energy detector beyond HSV/YCbCr `not_plant` heuristics + softmax confidence thresholds.
  - Combined triple-model ORT RSS measured locally at **`187.5 MB`** (`~72–94 ms/img` CPU); **production peak RSS under concurrent uploads on Render Free (`512 MB`) NOT load-tested**.

---

## G. Database Audit Summary
- **Engine:** TiDB Cloud MySQL over TLS (`ssl.create_default_context()`), `pool_pre_ping=True`, `pool_recycle=1800` (`backend/app/database.py:52`).
- **Tables:** **`45`** SQLAlchemy ORM model classes in `backend/app/models.py`.
- **Confirmed Live Connectivity:** `database_healthy: true`; live seeds confirmed for `v3.0-effv2s-int8-50c`, `PestCatalog (7 trained / 10 soon)`, `NutrientCatalog (8 trained / 3 soon)`.
- **Gaps:** No Alembic migrations (uses `_ensure_phase2_columns()` with `ALTER TABLE` f-strings on hardcoded tuples); **backup/restore on live TiDB Cloud MySQL NOT VERIFIED** in this audit; SQLite dev DBs (`backend/*.db`) exist locally (gitignored).

---

## H. Security Audit Results (OWASP Top 10 Defensive Review)
- **PASS:** Parameterized SQLAlchemy ORM queries (no raw user-input SQL string formatting); zero `eval()`/`exec()`/`pickle`/`shell=True`/`verify=False` in `backend/app/`; zero `dangerouslySetInnerHTML`/`innerHTML` in `frontend/src/`; no hardcoded credentials/API keys in Git; bcrypt hashing; JWT `token_version` revocation; `401` verified live on `/api/admin/overview` & `/api/admin/users`; Vercel sends `HSTS`, `nosniff`, `DENY`, `Referrer-Policy`; Render sends `nosniff`, `DENY`, `Referrer-Policy`, `Permissions-Policy`; CORS allowlist strictly matches Vercel + Capacitor origins.
- **OPEN FINDINGS:** See `AI_KISAN_DOCTOR_BUG_TRACKER.md` (`SEC-001` through `SEC-008`). Highest priority: **`SEC-001`** public `/uploads` static mount (certificates/attachments), **`SEC-002`** `JWT_SECRET_KEY` fail-open dev fallback, **`SEC-003`** missing rate limits on heavy AI/Gemini endpoints + unbounded `_RATE_BUCKETS`, **`SEC-004`** 6-char minimum expert password.

---

## I. Testing & QA Results
- **Passed (Live Verified in This Audit):**
  - `GET /api/health` → `200 OK`, `v3.0-effv2s-int8-50c`, `50` classes, `19` crops, `database_healthy: true`, `gemini_assistant_configured: true`.
  - `GET /api/transparency/models` → `200 OK`, `v3.0-effv2s-int8-50c`.
  - `GET /api/pests/catalog` → `200 OK`, `7` trained / `10` soon.
  - `GET /api/nutrients/catalog` → `200 OK`, `8` trained / `3` soon.
  - `GET /api/payments/config` → `200 OK`, `sandbox`, `live_payments_active: false`.
  - `GET /api/admin/overview` & `/api/admin/users` (unauth) → `HTTP 401`.
  - CORS `OPTIONS /api/scan` from Vercel origin → `200 OK`.
  - Vercel security headers → `HSTS`, `nosniff`, `DENY`, `Referrer-Policy`.
- **Previously Verified (Session E2E, not re-run in this read-only audit):** `POST /api/scan?lang=hi` (`5/5` Wave 2 crops), `POST /api/pests/scan` (`5/5` pests), `POST /api/nutrients/scan` (`5/5` nutrients), `POST /api/scan/unified` (all 3 models), `POST /api/assistant/rag` (`rag_gemini_gemini-2.5-flash`), `POST /api/chat` (`gemini`).
- **Not Executed / Blocked:**
  - Formal `pytest` / `Vitest` / `Playwright` suites (none exist in repo).
  - Concurrent load/stress test on Render Free `512 MB` RAM (avoided to protect live service).
  - Multi-user WebSocket live chat, admin session termination, Google Sign-In, Razorpay webhooks, Firebase push, Android device runtime tests (`NOT TESTED` in this audit pass).

---

## J–T. Deployment, Performance, Gaps, Technical Debt & Remaining Roadmap
- **Deployment:** Render Free (`$0/mo`, `1m` Docker builds, **ephemeral disk** — major blocker!), Vercel auto-deploy healthy, TiDB Cloud MySQL live (`TLS`). Note Render auto-deploy webhook occasionally lags and required manual deploy triggers on recent commits.
- **Performance:** `~72–94 ms/img` INT8 CPU inference locally (`+30–46 MB` RAM per model; **`187.5 MB` combined ORT RSS**). Potential cold-start lag (~30–60s after Render Free idle sleep) and CPU contention if 5+ farmers run `/api/scan/unified` (3 models × 3–7 TTA views) concurrently.
- **Legal / Safety:** Disclaimers present in `disease_kb.py`, `wave23_routes.py`, `wave45_routes.py`, `InfoPages.jsx` (explicitly warns against guaranteed diagnoses & never invents pesticide dosages; advises KVK consultation & Soil Health Card confirmation). Privacy/Terms pages exist in `InfoPages.jsx`, though **GDPR/DPDP formal data-export/account-deletion audit** is `NOT VERIFIED`.
- **Full Issue List & Phase 1–8 Plan:** See [AI_KISAN_DOCTOR_BUG_TRACKER.md](file:///c:/Users/sfayu/OneDrive/Videos/Desktop/PROJECTS/AI-KISAN-DOCTOR/AI_KISAN_DOCTOR_BUG_TRACKER.md) and [AI_KISAN_DOCTOR_REMAINING_ROADMAP.md](file:///c:/Users/sfayu/OneDrive/Videos/Desktop/PROJECTS/AI-KISAN-DOCTOR/AI_KISAN_DOCTOR_REMAINING_ROADMAP.md).
