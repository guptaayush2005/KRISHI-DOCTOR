# AI KISAN DOCTOR — Voice Assistant Report (`AI Kisan Voice Assistant`)

**Date:** `2026-12-28` | **Implementation:** `frontend/src/services/voiceService.js` + `frontend/src/pages/AssistantPage.jsx`

## 1. Architecture & Features
- **Provider Abstraction:** `setCustomVoiceProvider()` allows plugging in a future backend STT/TTS engine (e.g., Bhashini, Azure, Google Cloud Speech) without modifying UI components.
- **Voice Input (STT):** Start/Stop Mic (`48×48px`), live listening indicator (`aria-live="polite"`), interim speech preview, editable transcript input before sending, clear mic-permission error messaging, and Retry Mic button.
- **Voice Output (TTS):** Play / Pause / Resume / Stop / Repeat, adjustable speech speed (`0.75×`, `1.0×`, `1.2×`), Mute toggle, auto-speak toggle, Markdown symbol stripping (`cleanTextForSpeech()`).
- **Safety:** Voice commands never execute sensitive account actions; assistant answers continue coming strictly from live `api.ragChat` / `api.chat` (zero fake replies).

## 2. Honest 17-Language Voice Compatibility Matrix
*(Web Speech API depends on browser/OS installed voice packs — never claim universal native support!)*

| Code | Language | Locale | STT Status | TTS Status | Fallback Locale | Tested Status | Known Limitations |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `hi` | Hindi | `hi-IN` | `supported` | `supported` | — | Unit-tested | Widely supported on Chrome/Edge & Android Google Speech Services |
| `en` | English | `en-IN` | `supported` | `supported` | `en-US` | Unit-tested | Widely supported |
| **`bho`** | **Bhojpuri** | **`hi-IN`** | **`fallback`** | **`fallback`** | `hi-IN` | Unit-tested | **Native Bhojpuri Web Speech is unavailable in most browsers; uses Hindi proxy with clear warning** |
| `bn` | Bengali | `bn-IN` | `browser_dependent` | `browser_dependent` | `hi-IN` | Matrix verified | Needs Bengali voice pack on device |
| `pa` | Punjabi | `pa-IN` | `browser_dependent` | `browser_dependent` | `hi-IN` | Matrix verified | Needs Punjabi voice pack on device |
| `mr` | Marathi | `mr-IN` | `browser_dependent` | `browser_dependent` | `hi-IN` | Matrix verified | Needs Marathi voice pack on device |
| `gu` | Gujarati | `gu-IN` | `browser_dependent` | `browser_dependent` | `hi-IN` | Matrix verified | Needs Gujarati voice pack on device |
| `ta` | Tamil | `ta-IN` | `browser_dependent` | `browser_dependent` | `en-IN` | Matrix verified | Needs Tamil voice pack on device |
| `te` | Telugu | `te-IN` | `browser_dependent` | `browser_dependent` | `en-IN` | Matrix verified | Needs Telugu voice pack on device |
| `kn` | Kannada | `kn-IN` | `browser_dependent` | `browser_dependent` | `en-IN` | Matrix verified | Needs Kannada voice pack on device |
| `ml` | Malayalam | `ml-IN` | `browser_dependent` | `browser_dependent` | `en-IN` | Matrix verified | Needs Malayalam voice pack on device |
| **`or`** | **Odia** | `or-IN` | **`limited`** | **`limited`** | `hi-IN` | Matrix verified | Odia voices missing on many devices |
| **`as`** | **Assamese** | `as-IN` | **`limited`** | **`limited`** | `bn-IN` | Fallback unit-tested | Native Assamese rarely shipped; falls back cleanly to `bn-IN` / text |
| **`ur`** | **Urdu** | `ur-IN` | **`partial`** | **`partial`** | `hi-IN` | Locale unit-tested | Works on some Chrome/Android engines; RTL UI fully supported |
| `es` | Spanish | `es-ES` | `supported` | `supported` | — | Matrix verified | Widely supported |
| `fr` | French | `fr-FR` | `supported` | `supported` | — | Matrix verified | Widely supported |
| `ar` | Arabic | `ar-SA` | `browser_dependent` | `browser_dependent` | — | Matrix verified | RTL UI fully supported; needs Arabic voice pack |

## 3. Android WebView / Physical Device Caveat
- Physical-device Android WebView microphone/TTS testing: **NOT TESTED YET (awaiting physical Android device).**
- Recommended future upgrade: wire **Bhashini / cloud multilingual STT & TTS** via `setCustomVoiceProvider()` for native **Bhojpuri, Assamese, and Odia** voice accuracy.
