# AI KISAN DOCTOR — Mobile Release Report (`MOB-001`)

**Date:** `2026-12-28` | **Status:** **VERSIONED DEBUG APK v2.0.0 BUILT LOCALLY** | **Release Signing / Device QA:** **AWAITING SIGNING KEYSTORE & PHYSICAL DEVICE**

## 1. Capacitor & Android Project Audit
- **App ID:** `com.krishidoctor.app` | **App Name:** `KRISHI DOCTOR`
- **Version Bumped (`frontend/android/app/build.gradle`):** `versionCode 1 → 2`, `versionName "1.0" → "2.0.0"`
- **SDK Config (`variables.gradle`):** `minSdkVersion 26`, `compileSdkVersion 37`, `targetSdkVersion 37`
- **Production API (`frontend/.env.production`):** `https://krishi-doctor-api-849y.onrender.com` / `wss://krishi-doctor-api-849y.onrender.com`
- **Security Hardening (`AndroidManifest.xml` & `capacitor.config.json`):** `cleartext: false`, `allowBackup="false"`, `androidScheme: "https"`, `supportsRtl="true"`.
- **Permissions Verified:** `INTERNET`, `ACCESS_NETWORK_STATE`, `CAMERA`, `READ_MEDIA_IMAGES`, `RECORD_AUDIO`, `MODIFY_AUDIO_SETTINGS`, `ACCESS_COARSE_LOCATION`, `ACCESS_FINE_LOCATION`, `POST_NOTIFICATIONS`.
- **Synced Capacitor Plugins (`8`):** `@capacitor/app@9.0.3`, `camera@9.0.2`, `keyboard@9.0.0`, `network@9.0.3`, `preferences@9.0.3`, `push-notifications@9.0.3`, `splash-screen@9.0.3`, `status-bar@9.0.3`.
- **Nested-APK Hygiene Fix:** Removed `android/app/src/main/assets/public/downloads/` after `cap sync android` so the new APK does NOT recursively bundle the old `13 MB` `krishi-doctor.apk`.

## 2. Build Artifact Evidence
| Artifact | Path | Size (bytes) | Status |
| --- | --- | ---: | --- |
| **NEW v2.0.0 Debug APK** | `frontend/android/app/build/outputs/apk/debug/krishi-doctor-v2.0.0-debug.apk` | **`13,241,848`** | **BUILT (`BUILD SUCCESSFUL in 32s`, `290` tasks)** |
| **SHA-256 (v2.0.0)** | — | `210D8AAE4E4B78D24F495F181F05FE6062D632722A149B997A8BC030281C314D` | Verified |
| **Existing v1.0 APK** | `frontend/public/downloads/krishi-doctor.apk` | `13,292,994` | **UNTOUCHED** (`26-12-2026 03:16:31`) |

## 3. Remaining External Dependencies
- **Firebase FCM (`google-services.json`):** **`False` (missing)** — push notifications remain honestly inactive until Firebase config is placed in `frontend/android/app/google-services.json`.
- **Release Signing Keystore:** Required before generating signed release APK / Play Store `.aab` (never commit keystores/passwords).
- **Physical Android Device / Emulator QA:** Required to verify WebView mic permissions, SpeechRecognition, TalkBack, and camera upload on real hardware.
