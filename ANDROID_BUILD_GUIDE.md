# KRISHI DOCTOR — Android Build & Release Guide (Phase 4)

The Android application is built with **Capacitor** wrapping the existing React + Vite app in `frontend/`, sharing the **exact same FastAPI backend and database**.

## Features Included
- **Native Android App** (`com.krishidoctor.app`) with custom Forest Green (`#14532D`) launcher icon, splash screen, status bar, keyboard resize handling, and hardware back-button navigation.
- **Native Camera & Gallery** (`@capacitor/camera`) with client-side JPEG compression (`maxSide: 1280`, quality `0.82`) for fast rural 2G/3G uploads.
- **Real Offline Mode** (`@capacitor/network` + `@capacitor/preferences`): shows offline banner, serves cached reports & dashboard snapshots, queues supported pending actions for retry when connectivity returns, and **never** shows fake offline AI disease predictions.
- **Immediate Session Revocation**: every JWT carries `tv` (`token_version`). When an administrator suspends a user or clicks **Revoke** in `/admin`, the backend increments `token_version` and returns `401`/`403` with `X-Session-Revoked: true`, immediately clearing local tokens on the Android app on its next request or app resume.
- **HTTPS-Only Security**: `android:usesCleartextTraffic="false"`, `android:allowBackup="false"`, and `androidScheme: "https"`.
- **FCM Push Notifications** (`@capacitor/push-notifications`): automatically registers device tokens with `POST /api/devices/register` once Firebase is configured.

---

## Configure API URL (Required Before Release Build)

1. Copy `frontend/.env.android.example` → `frontend/.env.production`
2. Set your production HTTPS FastAPI backend URL:
   ```env
   VITE_API_BASE_URL=https://api.yourdomain.com
   VITE_GOOGLE_CLIENT_ID=your-web-oauth-client-id.apps.googleusercontent.com
   ```
3. Rebuild and sync web assets into Android:
   ```powershell
   cd frontend
   npm run build
   npx cap sync android
   ```

---

## Optional: Enable Firebase Cloud Messaging (FCM)

1. Create a Firebase project at https://console.firebase.google.com/
2. Add an Android app with package name **`com.krishidoctor.app`**
3. Download **`google-services.json`** and place it at:
   `frontend/android/app/google-services.json`
4. `build.gradle` automatically enables the `com.google.gms.google-services` plugin when `google-services.json` is present.
5. Never commit `google-services.json` or Firebase private keys to public repositories.

---

## Build APKs & Android App Bundle (AAB)

### 1. Debug APK
```powershell
cd frontend\android
.\gradlew.bat assembleDebug
```
Output: `frontend/android/app/build/outputs/apk/debug/app-debug.apk`

### 2. Release APK (Unsigned)
```powershell
cd frontend\android
.\gradlew.bat assembleRelease
```
Output: `frontend/android/app/build/outputs/apk/release/app-release-unsigned.apk`

### 3. Signed Release APK & Play Store AAB
Generate a keystore (store safely — never commit!):
```powershell
keytool -genkey -v -keystore krishi-release.jks -keyalg RSA -keysize 2048 -validity 10000 -alias krishi-doctor
```
Then build via **Android Studio** (`Build → Generate Signed Bundle / APK`) or supply Gradle signing properties via environment variables (`ORG_GRADLE_PROJECT_...`) — never hardcode signing passwords in `build.gradle`:
```powershell
.\gradlew.bat bundleRelease
```
Output AAB: `frontend/android/app/build/outputs/bundle/release/app-release.aab`
