# AI KISAN DOCTOR — Frontend & Regression Test Report

**Date:** `2026-12-28`

## 1. Vitest + React Testing Library (`frontend/src/test/app.test.jsx`)
- **Command:** `npm --prefix frontend test` (`vitest v5.1.2`, `jsdom`)
- **Result:** **`1 test file passed, 8/8 tests PASSED in 290ms` (`4.06s` total)**
- **Covered:**
  - All 17 supported language codes (`hi`, `en`, `bho`, `bn`, `pa`, `mr`, `gu`, `ta`, `te`, `kn`, `ml`, `or`, `as`, `ur`, `es`, `fr`, `ar`)
  - Live RTL toggle for **Urdu (`ur`)** and **Arabic (`ar`)** and LTR restore for `en`
  - Farmer-friendly primary navigation hrefs (`Home`, `Crop Doctor`, `Pest Detection`, `Nutrients`, `Ask AI Doctor`, `My History`)
  - Honest voice matrix checks (`bho=fallback`, `as=limited`, `or=limited`, `ur=ur-IN`, `hi=supported`)
  - Assamese → Bengali TTS voice fallback selection
  - Markdown symbol stripping (`cleanTextForSpeech`)
  - `AssistantPage` rendering (voice badge, speed control, mute button)
  - API error handling (`503 Assistant temporarily unavailable`)

## 2. Backend `pytest` Suite (`backend/tests/test_security_and_api.py`)
- **Command:** `venv\Scripts\python.exe -m pytest -v backend/tests`
- **Result:** **`11/11 PASSED, 2 deprecation warnings in 11.25s`**
- **New bug caught & fixed by tests in Phase 2:**
  - `storage_service._validate_content_type()` previously fell back to filename extension guessing when an invalid explicit MIME type (`text/html` on `.jpg`) was passed. Fixed to loudly raise `ValueError` immediately.
  - Added `test_supported_languages_include_assamese_and_urdu` (all 17 codes verified on `/api/languages`).

## 3. Production Vite Build
- **Command:** `npm --prefix frontend run build`
- **Result:** **`PASSED`** (`vite v6.4.6`, `2,120 modules transformed`, `9.85s`)

## 4. Playwright E2E Suite (`frontend/e2e/critical-flows.spec.js`)
- **Status:** Spec suite & `frontend/playwright.config.js` **authored (6 active tests + 1 gated fixture test)**.
- **Execution:** **NOT EXECUTED** (`@playwright/test` & Chromium binary not installed to avoid ~300 MB download without explicit approval).

## 5. GitHub Actions CI (`.github/workflows/ci.yml`)
- Updated `frontend-check` job to run **`npm test` (Vitest)** before `npm run build` (**not yet pushed to GitHub**).
