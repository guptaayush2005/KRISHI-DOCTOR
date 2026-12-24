# KRISHI DOCTOR — Cloud Deployment Guide

Recommended production architecture (preserves WebSockets, PyTorch MobileNetV3 model, and Cloud MySQL):

| Layer | Service | Folder / Config |
| --- | --- | --- |
| **Source Code** | GitHub | `https://github.com/guptaayush2005/KRISHI-DOCTOR` |
| **Frontend** | **Vercel** | `frontend/` (`frontend/vercel.json`) |
| **Backend (FastAPI + WebSocket + PyTorch)** | **Render** or **Railway** (Docker) | `Dockerfile`, `render.yaml` |
| **Cloud MySQL Database** | **Aiven for MySQL** (or **TiDB Cloud Serverless** / **Railway MySQL**) | SSL auto-enabled in `backend/app/database.py` |

> **Why not host the FastAPI backend on Vercel Serverless?**
> Vercel Serverless Functions do not support persistent WebSocket connections (`/ws/chat`, `/ws/notifications`) and cannot bundle PyTorch (`torch`/`torchvision` + MobileNetV3 model) within serverless size limits.

---

## Step 1: Create Cloud MySQL Database (Recommended: Aiven or TiDB Cloud)

1. Sign in to **Aiven** (`https://aiven.io`) or **TiDB Cloud** (`https://tidbcloud.com`) and create a free MySQL / MySQL-compatible cluster.
2. Copy the connection URI and convert the scheme to `mysql+pymysql://` (even `mysql://` is auto-converted by `backend/app/database.py`).
   - Aiven example:
     `mysql+pymysql://avnadmin:PASSWORD@HOST:PORT/defaultdb?ssl-mode=REQUIRED`
   - TiDB Cloud example:
     `mysql+pymysql://USER:PASSWORD@gateway01.REGION.prod.aws.tidbcloud.com:4000/krishi_doctor?ssl=true`
3. Tables are created automatically on first backend startup (`init_db()`).
   - Optionally set `DB_SSL_CA` if your provider gives a custom CA `.pem` file.

---

## Step 2: Deploy Backend (Render Blueprint — easiest)

1. Open **Render** (`https://render.com`) → **New +** → **Blueprint** → select `guptaayush2005/KRISHI-DOCTOR`.
2. Render automatically reads `render.yaml` and builds `Dockerfile` (CPU-only PyTorch + `model/crop_disease_model.pth`).
3. Fill in environment variables:
   - `DATABASE_URL`: your Cloud MySQL URL from Step 1
   - `CORS_ORIGINS`: `https://<your-app>.vercel.app` (add exact Vercel URL after Step 3)
   - `GOOGLE_CLIENT_ID`: *(optional)*
   - `GEMINI_API_KEY`: *(optional)*
4. After deploy, verify: `https://<your-backend>.onrender.com/api/health` → `"database": "mysql"`, `"database_healthy": true`, `"model.loaded": true`.

> **Alternative (Railway):** New Project → Deploy from GitHub repo → Railway detects `Dockerfile`. Add a Railway MySQL plugin and set `DATABASE_URL=${{MySQL.MYSQL_URL}}`.

---

## Step 3: Deploy Frontend on Vercel

1. Open **Vercel** (`https://vercel.com`) → **Add New Project** → import `guptaayush2005/KRISHI-DOCTOR`.
2. Configure:
   - **Root Directory:** `frontend`
   - **Framework Preset:** `Vite`
   - **Build Command:** `npm run build`
   - **Output Directory:** `dist`
3. Add Environment Variable:
   - `VITE_API_BASE_URL` = `https://<your-backend>.onrender.com`
   - *(Optional)* `VITE_WS_BASE_URL` = `wss://<your-backend>.onrender.com` (auto-derived from `VITE_API_BASE_URL` if omitted)
4. Click **Deploy**.
5. Copy your live Vercel URL (e.g. `https://krishi-doctor.vercel.app`) and paste it into the backend's `CORS_ORIGINS` env var on Render/Railway, then redeploy backend once.

---

## Step 4: Create First Admin User

Run once with your production `DATABASE_URL` exported:

```bash
python backend/create_admin.py
```

---

## Step 5: Build Production Android APK (optional)

Create `frontend/.env.production`:

```env
VITE_API_BASE_URL=https://<your-backend>.onrender.com
VITE_WS_BASE_URL=wss://<your-backend>.onrender.com
```

Then rebuild:

```powershell
cd frontend
npm run build
npx cap copy android
```
