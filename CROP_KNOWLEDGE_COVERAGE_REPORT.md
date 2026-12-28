# CROP_KNOWLEDGE_COVERAGE_REPORT — Universal Crop Registry

**Date:** `2026-12-28` | **Implementation:** `backend/app/crop_registry.py`, `backend/app/catalog_routes.py`, `frontend/src/pages/GlobalCropsPage.jsx`

## 1. Core Architectural Upgrade
Every crop in the **`77`-crop database catalog** now exposes **FOUR SEPARATE capability statuses** via **`GET /api/registry/summary`**, **`GET /api/registry/crops`**, and **`GET /api/registry/crops/{crop_key}`**:
- **`advisory_status`** — `ADVISORY ONLY` (RAG/KB guidance available)
- **`disease_ai_status`** — **`PARTIALLY SUPPORTED`** (`14` catalog entries mapped to `13` diseased model crops; `Citrus` maps to `orange` + `lemon`), **`EXPERIMENTAL`** (`6` healthy-only crops), **`NOT YET SUPPORTED`** (`57` catalog crops)
- **`pest_ai_status`** — `EXPERIMENTAL` (generic 7-pest macro classifier; `field_test=null`)
- **`nutrient_ai_status`** — `EXPERIMENTAL` (CoLeaf coffee-leaf trained 8-nutrient screening; NOT universal across all crops!)

## 2. Unsupported-Crop Safety Message (Verified in API & UI)
> `"इस फसल के लिए अभी verified AI image diagnosis उपलब्ध नहीं है। आप इस फसल से संबंधित सवाल पूछ सकते हैं या कृषि विशेषज्ञ से सलाह ले सकते हैं।"`
Direct action buttons link straight to **AI Assistant (`/assistant`)** and **Verified Expert Consultation (`/live-experts`)**.

## 3. Priority 12 Indian Crops & Chandauli Pilot Readiness
- **Priority 12 Flagged (`is_priority_12`):** `wheat`, `rice`, `maize`, `tomato`, `potato`, `mustard`, `sugarcane`, `cotton`, `chilli`, `onion`, `soybean`, `chickpea`.
  - **Disease AI `PARTIALLY SUPPORTED`:** `tomato`, `potato`, `rice`, `maize`.
  - **Healthy-only `EXPERIMENTAL`:** `soybean`.
  - **`NOT YET SUPPORTED` (Advisory Only):** `wheat`, `mustard`, `sugarcane`, `cotton`, `chilli`, `onion`, `chickpea`.
- **Chandauli / Purvanchal Pilot Set (`is_chandauli_pilot_crop`):** `rice`, `wheat`, `maize`, `potato`, `tomato`, `mustard`, `chickpea`, `pigeon_pea`, `lentil`, `onion`, `garlic`, `brinjal`, `chilli`, `pea`, `sugarcane`.
- **Status:** **PARTIALLY COMPLETED** (Registry live locally; full structured ICAR-verified agronomy datasheet per crop needs editorial/expert curation — zero invented values added).
