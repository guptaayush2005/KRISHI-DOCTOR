# Android Release Signing, FCM & Physical Device QA Guide (`MOB-001`)

> **SECURITY RULE:** Never commit `*.jks`, `*.keystore`, keystore passwords, or `google-services.json` private tokens to Git. Always keep release signing keys outside the repository.

## 1. Secure Release Keystore Creation (One-Time, Owner Only)
```bash
keytool -genkey -v -keystore ~/secrets/krishi-doctor-release.jks \
  -alias krishi-doctor -keyalg RSA -keysize 2048 -validity 10000
```
Back up the `.jks` file and password in a password manager (losing it prevents Play Store updates!).

## 2. Building Signed Release APK / Play Store AAB
Set env vars only in your local build shell or encrypted CI secrets:
```powershell
$env:KD_KEYSTORE_PATH="C:\secrets\krishi-doctor-release.jks"
$env:KD_KEYSTORE_PASSWORD="<from password manager>"
$env:KD_KEY_ALIAS="krishi-doctor"
$env:KD_KEY_PASSWORD="<from password manager>"
cd frontend/android
.\gradlew.bat assembleRelease bundleRelease
```
Outputs (never overwrite v1.0 until QA passes!):
- `app/build/outputs/apk/release/app-release.apk` (signed when env vars exist; unsigned otherwise)
- `app/build/outputs/bundle/release/app-release.aab` (Google Play)

## 3. Firebase Cloud Messaging (`google-services.json`)
1. Firebase Console → Project Settings → Add Android App (`com.krishidoctor.app`).
2. Download `google-services.json` and place locally at `frontend/android/app/google-services.json` (already gitignored).
3. `build.gradle` automatically activates `com.google.gms.google-services` only when the file exists.
4. Backend: set `FIREBASE_SERVICE_ACCOUNT_JSON` (or Admin SDK path) in Render env vars — never commit it.

## 4. Physical Android Device QA Checklist (Required Before Production Publish)
- [ ] Cold launch splash screen + status bar color (`#14532D`)
- [ ] Camera capture & gallery upload on disease, pest, and nutrient scanners
- [ ] Microphone permission prompt & `SpeechRecognition` / `SpeechSynthesis` in Hindi, English, Urdu (RTL)
- [ ] Offline banner + cached report access when airplane mode enabled (no fake AI predictions)
- [ ] Push notification delivery & tap-to-open without crashing (Android 13+ `POST_NOTIFICATIONS`)
- [ ] Admin session revocation invalidates stored token on next API call
- [ ] Horizontal-scroll & soft-keyboard overlap check on 360×800 and 390×844 phones
