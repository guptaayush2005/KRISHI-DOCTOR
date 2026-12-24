# KRISHI DOCTOR — Multilingual AI Crop Disease Platform

KRISHI DOCTOR is an AI-assisted digital agriculture platform where farmers upload or capture a crop leaf photo and receive honest disease screening, symptom breakdowns, weather-based disease risk, organic and safe management guidance, and downloadable PDF reports across **12 Indian languages**.

> **Existing Streamlit prototype preserved:** `app.py`, `advice_engine.py`, `weather_risk.py`, `weather_service.py`, `test_image.py`, `model/`, `training/`, and `data/` remain intact.

---

## Architecture Overview

| Layer | Technology | Location |
| --- | --- | --- |
| **Frontend** | React 19 + Vite + React Router + Recharts + Lucide Icons | `frontend/` |
| **Backend API** | Python FastAPI + SQLAlchemy ORM + JWT + bcrypt | `backend/` |
| **AI Model** | Genuine PyTorch **MobileNetV3-Small** (15 PlantVillage classes) | `model/crop_disease_model.pth` |
| **Database** | SQLite (zero-config default) or **MySQL** via `DATABASE_URL` | `backend/app/database.py` |
| **Weather Risk** | Live **Open-Meteo** API + existing `weather_service.py` / `weather_risk.py` / `advice_engine.py` | `backend/app/weather_adapter.py` |
| **PDF Reports** | ReportLab backend PDF + Browser Print-to-PDF for crisp Indic shaping | `backend/app/pdf_service.py` |
| **AI Assistant** | Built-in multilingual agricultural KB + optional **Google Gemini API** | `backend/app/assistant_service.py` |

### Supported AI Model Classes (15 Classes across 3 Crops)
- **Tomato (10):** Late Blight, Early Blight, Bacterial Spot, Leaf Mold, Septoria Leaf Spot, Two-Spotted Spider Mite, Target Spot, Tomato Mosaic Virus, Yellow Leaf Curl Virus, Healthy
- **Potato (3):** Early Blight, Late Blight, Healthy
- **Bell Pepper (2):** Bacterial Spot, Healthy

### Supported Languages (12 Indian Languages)
Hindi (`hi`, default), English (`en`), Bhojpuri (`bho`), Punjabi (`pa`), Marathi (`mr`), Gujarati (`gu`), Bengali (`bn`), Tamil (`ta`), Telugu (`te`), Kannada (`kn`), Malayalam (`ml`), Odia (`or`).

---

## Quick Start (Local Development)

### 1. Start the FastAPI Backend

```powershell
# From project root (AI-KISAN-DOCTOR)
.\venv\Scripts\python.exe -m uvicorn app.main:app --app-dir backend --reload --host 127.0.0.1 --port 8000
```

- API docs: http://127.0.0.1:8000/docs
- Health check: http://127.0.0.1:8000/api/health

### 2. Start the React Frontend

```powershell
cd frontend
npm install
npm run dev
```

- Open: http://localhost:5173

*(Vite automatically proxies `/api` and `/uploads` to `http://127.0.0.1:8000`.)*

### 3. (Optional) Run the Legacy Streamlit Prototype

```powershell
.\venv\Scripts\streamlit.exe run app.py
```

---

## Optional Production Configuration

Copy `backend/.env.example` → `backend/.env` and `frontend/.env.example` → `frontend/.env`:

### MySQL Database
```env
DATABASE_URL=mysql+pymysql://krishi_user:STRONG_PASSWORD@localhost:3306/krishi_doctor?charset=utf8mb4
```
SQLAlchemy automatically creates all tables (`users`, `scans`, `chat_messages`, `contact_messages`) on startup.

### Google Sign-In
Set your OAuth 2.0 Web Client ID in **both** files:
- `backend/.env`: `GOOGLE_CLIENT_ID=your-client-id.apps.googleusercontent.com`
- `frontend/.env`: `VITE_GOOGLE_CLIENT_ID=your-client-id.apps.googleusercontent.com`

### Live Gemini AI Krishi Assistant & Regional Report Translation
```env
GEMINI_API_KEY=your-gemini-api-key
GEMINI_MODEL=gemini-2.5-flash
```
When not configured, the platform uses its built-in multilingual agricultural advisory engine and honestly labels the active engine (`Built-in Agri KB` vs `Gemini AI`).

---

## Phase 2 Additions

- **Advanced AI Inference**: Automatic gentle lighting/contrast normalization, multi-crop Test-Time Augmentation (TTA), multi-leaf quadrant analysis, crop-level probability aggregation, severe vs. soft blur warnings, improved non-plant/UI rejection, and Top-4 real model alternatives.
- **Enhanced 8-Section Reports**: Overview, Symptoms, Possible Causes, Organic Treatment, Chemical Guidance (with safe active-ingredient references & NO invented dosages), **Irrigation Recommendations**, **Follow-Up Care**, and Prevention.
- **Farmer Voice Assistant**: Speech-to-text microphone input + Text-to-speech read-aloud per message, Stop Speaking button, Auto-read toggle, and regional Indian voice selection.
- **Smart Scan History & Compare**: Search, crop/disease/status filters, direct PDF download, individual delete, strict per-user/guest ownership isolation, and side-by-side **Compare Reports** (`/compare`).
- **Farmer Analytics Dashboard**: Real DB-computed monthly scan activity chart, recently analyzed crops chips, frequently detected diseases, and health distribution.
- **Secure Admin Dashboard (`/admin`)**: Protected by strict role-based access control (`role == "admin"`). Includes total farmers/analyses, user suspension/reactivation, scan moderation, disease & language usage stats, and live system/model health.

### Create an Administrator Account

```powershell
.\venv\Scripts\python.exe backend\create_admin.py admin@example.com "StrongPass123!" "KRISHI Admin"
```

*(Admin panel links are hidden from normal farmer accounts and all `/api/admin/*` endpoints return `401`/`403` to unauthorized callers.)*

---

## Production Build

```powershell
cd frontend
npm run build
```

Serve `frontend/dist/` behind Nginx or a static host and proxy `/api` and `/uploads` to the FastAPI backend (`uvicorn app.main:app --app-dir backend --host 0.0.0.0 --port 8000`).

---

## Responsible AI Disclaimer
AI analysis is an initial screening assessment, **not** a guaranteed diagnosis. Unclear, low-confidence, or non-plant photos are flagged honestly. Farmers should always consult a local agricultural expert or Krishi Vigyan Kendra (KVK) before applying pesticides or chemical treatments.
