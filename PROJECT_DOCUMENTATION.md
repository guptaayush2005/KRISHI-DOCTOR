# KRISHI DOCTOR — Final Project & Production Documentation (v3.0)

Complete engineering, security, AI validation, deployment, and operations documentation for **KRISHI DOCTOR** across Web, FastAPI Backend, and Android Mobile App.

---

## 1. Project Architecture

```
Farmer (Responsive Web / Android APK via Capacitor)
        │  HTTPS / JSON / Multipart Uploads (JWT + X-Guest-Id)
        ▼
FastAPI Backend (backend/app/)
  ├── Security Middleware (Headers, Rate Limiter, Safe Error Handler, CORS)
  ├── PyTorch MobileNetV3-Small Inference (TTA + Multi-Leaf + Quality Checks)
  ├── Open-Meteo Live Weather & 5-Day Forecast Adapter
  ├── Multilingual Knowledge Base & Gemini AI Assistant (optional key)
  ├── ReportLab PDF Generator
  └── SQLAlchemy ORM (SQLite local default / MySQL production)
        │
        ▼
Database + Optimized Image Storage (backend/uploads/)
```

---

## 2. Frontend Structure (`frontend/`)
- **Framework:** React 19 + Vite 6 + React Router 7 + Recharts + Lucide Icons + Capacitor 9
- **Code Splitting:** Every route uses `React.lazy()` + `<Suspense>` (main chunk reduced from `952 kB` → `390 kB`).
- **Key Routes:**
  - Public (SEO-indexed): `/`, `/scan`, `/advisory`, `/ecosystem`, `/schemes`, `/community`, `/about`, `/contact`, `/privacy`, `/terms`
  - Private (excluded via `robots.txt`): `/dashboard`, `/results/:id`, `/compare`, `/monitoring`, `/farms`, `/profile`, `/auth`, `/admin` (RBAC-only)
- **SEO:** Open Graph metadata, JSON-LD `WebApplication` schema (`frontend/index.html`), `frontend/public/robots.txt`, `frontend/public/sitemap.xml`.

---

## 3. Backend Structure (`backend/app/`)
- `main.py` — App lifecycle, security headers, rate limiting, safe error handling, auth, scan, PDF, dashboard, admin, weather, chat, contact
- `ml_service.py` — MobileNetV3-Small inference, exposure normalization, TTA, multi-leaf detection, blur/non-plant rejection
- `disease_kb.py` + `phase2_care.py` — 8-section disease profiles for all 15 PlantVillage classes
- `phase3_services.py` — Species/leaf intelligence, 5-day Open-Meteo forecast & alerts, ICAR-aligned soil analyzer, smart advisory, 7 official government schemes
- `phase3_routes.py` — Weather forecast, advisory, crop monitoring, soil health, schemes, notifications, community Q&A, admin analytics/CSV export, FCM device tokens, session revocation
- `phase6_routes.py` — Community saves/nested replies, verified experts & consultations, multi-farm/fields/expenses, knowledge library, planning calculators, crop calendar, admin broadcast, account deletion
- `auth.py` — `bcrypt` password hashing, JWT (`tv` token_version revocation), Google ID-token verification, `require_admin` RBAC
- `pdf_service.py` — ReportLab PDF generator embedding uploaded photos
- `backup_db.py` — Safe online SQLite backup + `uploads.zip` archiving + retention policy
- `validate_model.py` — Independent PyTorch evaluation on `dataset/val/`
- `create_admin.py` — Safe CLI admin creator/promoter

---

## 4. Database Schema (SQLAlchemy ORM)
- Core: `users` (with `role`, `is_active`, `token_version`, `last_active_at`), `scans`, `chat_messages`, `contact_messages`
- Monitoring & Intelligence: `crop_records`, `crop_progress_logs`, `soil_reports`, `notifications`, `notification_preferences`, `device_tokens`, `system_logs`
- Ecosystem: `community_posts`, `community_replies` (nested via `parent_reply_id`), `community_likes`, `community_saves`, `expert_profiles` (admin-verified only), `expert_consultations`, `farms`, `farm_fields`, `farm_expenses`, `knowledge_articles`, `saved_articles`

All schema additions use idempotent startup migrations (`database.py:_ensure_phase2_columns`) so existing records are never deleted.

---

## 5. Key API Endpoints
- **System:** `GET /api/health`, `GET /api/languages`, `GET /api/diseases`
- **Auth & Account:** `POST /api/auth/register`, `POST /api/auth/login`, `POST /api/auth/google`, `GET /api/auth/me`, `PUT /api/auth/profile`, `DELETE /api/auth/account`
- **AI Disease Screening:** `POST /api/scan`, `GET /api/scans`, `GET /api/scans/compare`, `GET /api/scans/{id}`, `PATCH /api/scans/{id}/save`, `DELETE /api/scans/{id}`, `GET /api/scans/{id}/pdf`
- **Dashboard & Monitoring:** `GET /api/dashboard/stats`, `CRUD /api/crops`, `POST /api/crops/{id}/logs`, `CRUD /api/farms`, `POST /api/farms/{id}/fields`, `POST /api/farms/{id}/expenses`
- **Intelligence:** `GET /api/weather/forecast`, `POST /api/advisory`, `POST /api/soil/analyze`, `GET /api/soil/reports`, `GET /api/schemes`, `GET /api/knowledge`, `POST /api/tools/plan`, `GET /api/tools/crop-calendar`
- **Ecosystem:** `POST /api/chat`, `GET /api/community/posts`, `POST /api/community/posts`, `POST /api/community/posts/{id}/nested-reply`, `POST /api/community/posts/{id}/save`, `GET /api/experts`, `POST /api/consultations`, `GET /api/notifications`, `POST /api/notifications/sync`, `PUT /api/notifications/preferences`
- **Android Push:** `POST /api/devices/register`, `DELETE /api/devices/unregister`
- **Admin (RBAC Required):** `GET /api/admin/overview`, `GET /api/admin/analytics`, `GET /api/admin/analytics/export`, `GET /api/admin/users`, `PATCH /api/admin/users/{id}/status`, `POST /api/admin/users/{id}/revoke-sessions`, `GET /api/admin/scans`, `DELETE /api/admin/scans/{id}`, `POST /api/admin/experts`, `PATCH /api/admin/experts/{id}/verify`, `POST /api/admin/consultations/{id}/respond`, `POST /api/admin/notifications/broadcast`, `POST /api/admin/knowledge`, `PATCH /api/admin/community/posts/{id}/moderate`

Interactive OpenAPI docs available at `/docs`.

---

## 6. AI Model Documentation
See full per-class metrics in **`MODEL_VALIDATION_REPORT.md`**:
- **Model:** MobileNetV3-Small (`model/crop_disease_model.pth`, 5.98 MB)
- **Dataset:** PlantVillage (`dataset/train/` & `dataset/val/`) — 15 classes across Tomato, Potato, Bell Pepper
- **Measured Validation Accuracy (`dataset/val/`, 4,134 images):** **93.78%** (`3,877 / 4,134`)
- **Measured Macro F1-Score:** **93.37%**
- **Known Limitations:** Controlled single-leaf training domain; field photos with heavy glare, occlusion, or unsupported crops may yield lower accuracy and are flagged honestly via confidence + entropy + foliage checks.

---

## 7. Security Audit Summary
| Control | Status | Implementation |
| --- | --- | --- |
| Password hashing | Implemented | Salted `bcrypt` |
| Auth & revocation | Implemented | JWT with `token_version` (`tv`); instant `401`/`403` + `X-Session-Revoked: true` on suspend/revoke |
| RBAC | Implemented | `require_admin` on all `/api/admin/*` routes |
| User data isolation | Implemented | Strict `user_id` scoping (and `X-Guest-Id` for guest sessions) |
| Upload validation | Implemented | Extension + PIL format verification + size limit + UUID filenames + JPEG re-encode |
| Rate limiting | Implemented | Sliding-window per-IP limits on `/api/auth/*`, `/api/scan`, `/api/contact` (`429`) |
| Security headers | Implemented | `X-Content-Type-Options`, `X-Frame-Options: DENY`, `Referrer-Policy`, `Permissions-Policy` |
| Safe errors | Implemented | Generic `500` JSON responses; details logged server-side to `system_logs` |
| Android transport | Implemented | `android:usesCleartextTraffic="false"`, `android:allowBackup="false"`, `androidScheme: "https"` |
| Secrets management | Verified | Zero hardcoded API keys, DB passwords, or signing keys in frontend or APK |

---

## 8. Backup & Disaster Recovery
Run manually or schedule via Task Scheduler / cron:
```powershell
.\venv\Scripts\python.exe backend\backup_db.py
```
- Uses SQLite's safe online `.backup()` API into `backend/backups/backup_<timestamp>/krishi_doctor.db`.
- Archives `backend/uploads/` into `uploads.zip`.
- Retains newest `KEEP_BACKUPS` sets (default: `7`).
- **For MySQL in production:** run `mysqldump --single-transaction -u <user> -p krishi_doctor > backup.sql` daily and sync to encrypted off-site storage.
- **Restore (SQLite):** stop backend, copy `krishi_doctor.db` back to `backend/`, extract `uploads.zip` into `backend/uploads/`, and restart backend.

---

## 9. Deployment Instructions
1. Set production env vars in `backend/.env` (`ENV=production`, strong `JWT_SECRET_KEY`, `DATABASE_URL=mysql+pymysql://...`, strict `CORS_ORIGINS`).
2. Build frontend: `cd frontend && npm run build` (deploy `frontend/dist/` over HTTPS with SPA fallback to `index.html`).
3. Run FastAPI behind Gunicorn/Uvicorn + Nginx reverse proxy forwarding `/api/*` and `/uploads/*`.
4. Run `python backend/create_admin.py <email> <strong-password> "Admin Name"`.
5. For Android release signing, follow **`ANDROID_BUILD_GUIDE.md`**.

---

## 10. Pending Optional Configurations
- **MySQL Server** (defaults cleanly to SQLite locally)
- **Google OAuth Client ID** (`GOOGLE_CLIENT_ID` / `VITE_GOOGLE_CLIENT_ID`)
- **Gemini API Key** (`GEMINI_API_KEY`) for open-ended generative AI & dynamic regional body translation
- **Firebase `google-services.json`** for live FCM push delivery on Android
- **Android Release Keystore** for signing `app-release-unsigned.apk` and `app-release.aab`
