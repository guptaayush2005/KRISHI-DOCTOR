# KRISHI DOCTOR (NEXTAAPX) — Production Secrets & External Integration Setup Guide

> [!CAUTION]
> **NEVER** commit secrets, API keys, private service-account JSONs, or `google-services.json` to GitHub, and **NEVER** expose backend secrets in `frontend/` (`VITE_*` variables are bundled publicly in the browser & APK!).

Configure all variables below **strictly in your Render Backend Environment** (`https://dashboard.render.com/web/srv-dcmfng6i0phs738cfh40` → **Environment**).

---

## 1. Google Gemini API (Optional LLM Synthesis for RAG AI Assistant)
Current status: **Awaiting configuration** (grounded ICAR/FAO RAG KB works automatically without Gemini!).
- **Get key:** Google AI Studio → Create API Key.
- **Render env vars:**
  ```env
  GEMINI_API_KEY=<your-gemini-api-key>
  GEMINI_MODEL=gemini-2.5-flash
  ```
- **Verify:** `POST /api/assistant/rag` returns `"engine": "rag_gemini_gemini-2.5-flash"` along with traceable `"sources": [...]`.

---

## 2. Razorpay Payments (Live Consultation Billing)
Current status: **Sandbox mode active by default** (`PAYMENTS_MODE=sandbox`). Do **not** switch to `live` until business KYC, merchant approval, and settlement compliance are confirmed.
- **Get keys:** Razorpay Dashboard → Account & Settings → API Keys (start with **Test Mode** keys!).
- **Render env vars:**
  ```env
  PAYMENTS_MODE=sandbox
  RAZORPAY_KEY_ID=<rzp_test_or_live_key_id>
  RAZORPAY_KEY_SECRET=<rzp_test_or_live_secret>
  RAZORPAY_WEBHOOK_SECRET=<webhook-signing-secret>
  DEFAULT_COMMISSION_PERCENT=10.0
  ```
- **Webhook URL to configure in Razorpay:** `https://krishi-doctor-api-849y.onrender.com/api/payments/webhook`
- **Verify:** `GET /api/payments/config` confirms active mode without ever leaking `RAZORPAY_KEY_SECRET`.

---

## 3. Firebase Cloud Messaging (Android Native Push Notifications)
Current status: **Safely disabled (no crash!) awaiting `google-services.json`**. In-app bell + banner notifications already work live from the backend.
- **Setup steps:**
  1. Create a Firebase project at `https://console.firebase.google.com/`.
  2. Add an Android app with exact package name **`com.krishidoctor.app`**.
  3. Download **`google-services.json`** and place it locally (gitignored!) at:
     ```text
     frontend/android/app/google-services.json
     ```
  4. Rebuild the APK (`gradlew.bat assembleDebug --no-daemon`).
  5. `MainActivity.java`'s `KrishiNativeBridge.isPushConfigured()` automatically detects `google_app_id` and safely enables native FCM registration!
  6. Keep any Firebase Admin SDK service-account JSON **backend-only** (never inside the APK!).

---

## 4. Cloudflare R2 / AWS S3 (Persistent Image & Model Artifact Storage)
Current status: **Local filesystem (`local`) awaiting credentials**. Render Free disk is ephemeral — configure R2 (`$0` egress) or S3 for permanent uploaded photos & model artifacts.
- **Render env vars:**
  ```env
  STORAGE_BACKEND=s3
  S3_ENDPOINT_URL=https://<account-id>.r2.cloudflarestorage.com
  S3_BUCKET=krishi-doctor-media
  S3_ACCESS_KEY_ID=<your-r2-access-key-id>
  S3_SECRET_ACCESS_KEY=<your-r2-secret-access-key>
  S3_PUBLIC_BASE_URL=https://media.yourdomain.com
  ```
- **Verify:** `GET /api/transparency/models` shows `"storage": { "backend": "s3", "persistent": true }`.

---

## 5. Admin Account Bootstrap (Env-Only, Zero Hardcoded Passwords)
```env
ADMIN_ID=<your-admin-id>
ADMIN_PASSWORD=<strong-unique-password-min-8-chars>
JWT_SECRET_KEY=<long-random-64-char-secret>
```
Run `python backend/create_admin.py` only when creating/resetting manually; Render startup bootstraps idempotently without duplicates.

---

## 6. Local GPU Training Setup (Detected: NVIDIA GeForce RTX 3050, 4 GB VRAM)
Keep the CUDA PyTorch environment **outside OneDrive** to save cloud sync quota:
```powershell
py -3.12 -m venv C:\kd_gpu_venv
C:\kd_gpu_venv\Scripts\pip install --index-url https://download.pytorch.org/whl/cu124 torch torchvision
C:\kd_gpu_venv\Scripts\pip install pillow numpy matplotlib onnx ultralytics boto3
```
Use `--batch-size 16` on 4 GB VRAM (or run the 3 ready notebooks on Google Colab T4 / Kaggle GPU for 15–16 GB VRAM).

