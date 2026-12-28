# AI KISAN DOCTOR — Multilingual Support Report (17 Languages)

**Date:** `2026-12-28` | **Default:** Hindi (`hi`) | **RTL Supported:** **Urdu (`ur`) & Arabic (`ar`)**

## 1. Supported Languages (`backend/app/config.py` & `frontend/src/i18n/`)
`hi` (Hindi), `en` (English), `bho` (Bhojpuri), `bn` (Bengali), `pa` (Punjabi), `mr` (Marathi), `gu` (Gujarati), `ta` (Tamil), `te` (Telugu), `kn` (Kannada), `ml` (Malayalam), `or` (Odia), **`as` (Assamese — NEW)**, **`ur` (Urdu RTL — NEW)**, `es` (Spanish), `fr` (French), `ar` (Arabic RTL).

## 2. Verified Changes
- Added **`as` (অসমীয়া)** and **`ur` (اردو, `dir: 'rtl'`)** to:
  - `backend/app/config.py` (`SUPPORTED_LANGUAGES`) — verified via `pytest` `test_supported_languages_include_assamese_and_urdu` (**PASSED**).
  - `frontend/src/i18n/translations.js` + `frontend/src/i18n/global_langs.js` (core UI strings for nav, hero, features, scanner, result confidence, voice assistant, footer).
  - `frontend/src/context/LanguageContext.jsx` — automatically sets `document.documentElement.dir = 'rtl'` for **both `ur` and `ar`**, verified via Vitest (**PASSED**).
  - `frontend/index.html` — added **`Noto Sans Arabic`** Google Font (covers Arabic & Urdu cleanly) and updated `inLanguage` JSON-LD + `og:description`.
- Fixed stale `"15 classes"` / `"12 Indian Languages"` copy in `hi`, `en`, `es`, `fr`, `ar`.

## 3. Honest Coverage Notes
- Core navigation, hero, scanner, result labels, assistant header, and footer are translated across `as` and `ur`; deep secondary pages (schemes, mandi, community long-form copy) fall back gracefully to Hindi/English via `LanguageContext` rather than showing blank keys or broken placeholders.
- Regional agricultural terminology dictionary & native speaker proofreading for `as`, `ur`, `bho`, and South Indian scripts remain recommended before wide regional rollout.
