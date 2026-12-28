/**
 * AI Kisan Voice Assistant — Provider-abstracted Speech-to-Text (STT) & Text-to-Speech (TTS).
 *
 * Design principles:
 * - Never claims equal native Web Speech support for every Indian language.
 * - Explicitly documents fallback locales (e.g., Bhojpuri -> hi-IN proxy, Assamese -> bn-IN/hi-IN fallback).
 * - Supports plugging in a future backend STT/TTS provider via setCustomVoiceProvider() without rewriting UI.
 * - Keeps UI responsive and safe inside both desktop browsers and Android WebView.
 */

export const VOICE_COMPATIBILITY_MATRIX = {
  hi: { code: 'hi', locale: 'hi-IN', stt: 'supported', tts: 'supported', fallbackLocale: null, note: 'Widely supported on Chrome/Edge & Android Google Speech Services.' },
  en: { code: 'en', locale: 'en-IN', stt: 'supported', tts: 'supported', fallbackLocale: 'en-US', note: 'Widely supported across browsers and Android devices.' },
  bho: { code: 'bho', locale: 'hi-IN', stt: 'fallback', tts: 'fallback', fallbackLocale: 'hi-IN', note: 'Native Bhojpuri Web Speech is unavailable in most browsers; uses Hindi (hi-IN) proxy with clear user notice.' },
  bn: { code: 'bn', locale: 'bn-IN', stt: 'browser_dependent', tts: 'browser_dependent', fallbackLocale: 'hi-IN', note: 'Supported on Chrome/Android with Bengali language pack installed.' },
  pa: { code: 'pa', locale: 'pa-IN', stt: 'browser_dependent', tts: 'browser_dependent', fallbackLocale: 'hi-IN', note: 'Supported on Chrome/Android with Punjabi voice pack.' },
  mr: { code: 'mr', locale: 'mr-IN', stt: 'browser_dependent', tts: 'browser_dependent', fallbackLocale: 'hi-IN', note: 'Supported on Chrome/Android with Marathi voice pack.' },
  gu: { code: 'gu', locale: 'gu-IN', stt: 'browser_dependent', tts: 'browser_dependent', fallbackLocale: 'hi-IN', note: 'Supported on Chrome/Android with Gujarati voice pack.' },
  ta: { code: 'ta', locale: 'ta-IN', stt: 'browser_dependent', tts: 'browser_dependent', fallbackLocale: 'en-IN', note: 'Supported on Chrome/Android with Tamil voice pack.' },
  te: { code: 'te', locale: 'te-IN', stt: 'browser_dependent', tts: 'browser_dependent', fallbackLocale: 'en-IN', note: 'Supported on Chrome/Android with Telugu voice pack.' },
  kn: { code: 'kn', locale: 'kn-IN', stt: 'browser_dependent', tts: 'browser_dependent', fallbackLocale: 'en-IN', note: 'Supported on Chrome/Android with Kannada voice pack.' },
  ml: { code: 'ml', locale: 'ml-IN', stt: 'browser_dependent', tts: 'browser_dependent', fallbackLocale: 'en-IN', note: 'Supported on Chrome/Android with Malayalam voice pack.' },
  or: { code: 'or', locale: 'or-IN', stt: 'limited', tts: 'limited', fallbackLocale: 'hi-IN', note: 'Odia TTS/STT voices are missing on many devices; falls back to Hindi/text.' },
  as: { code: 'as', locale: 'as-IN', stt: 'limited', tts: 'limited', fallbackLocale: 'bn-IN', note: 'Assamese Web Speech support is limited across browsers; falls back to Bengali/text.' },
  ur: { code: 'ur', locale: 'ur-IN', stt: 'partial', tts: 'partial', fallbackLocale: 'hi-IN', note: 'Urdu works on some Chrome/Android engines (RTL UI fully supported).' },
  es: { code: 'es', locale: 'es-ES', stt: 'supported', tts: 'supported', fallbackLocale: null, note: 'Widely supported across browsers and Android devices.' },
  fr: { code: 'fr', locale: 'fr-FR', stt: 'supported', tts: 'supported', fallbackLocale: null, note: 'Widely supported across browsers and Android devices.' },
  ar: { code: 'ar', locale: 'ar-SA', stt: 'browser_dependent', tts: 'browser_dependent', fallbackLocale: null, note: 'Supported on modern Chrome/Safari/Android with Arabic voice pack (RTL UI fully supported).' },
};

let _customProvider = null;

/** Allow future backend/cloud STT & TTS provider injection without modifying UI components. */
export function setCustomVoiceProvider(provider) {
  _customProvider = provider || null;
}

export function getVoiceCompatibility(langCode) {
  return (
    VOICE_COMPATIBILITY_MATRIX[langCode] || {
      code: langCode,
      locale: 'hi-IN',
      stt: 'fallback',
      tts: 'fallback',
      fallbackLocale: 'hi-IN',
      note: 'Using Hindi fallback voice locale.',
    }
  );
}

export function isBrowserSttAvailable() {
  if (typeof window === 'undefined') return false;
  return Boolean(window.SpeechRecognition || window.webkitSpeechRecognition || _customProvider?.startRecognition);
}

export function isBrowserTtsAvailable() {
  if (typeof window === 'undefined') return false;
  return Boolean('speechSynthesis' in window || _customProvider?.speak);
}

export function findBestTtsVoice(voices, langCode) {
  const info = getVoiceCompatibility(langCode);
  const list = Array.isArray(voices) ? voices : [];
  if (!list.length) return { voice: null, usedFallback: info.tts === 'fallback', locale: info.locale };

  const targetLocale = info.locale.toLowerCase();
  const targetPrefix = targetLocale.split('-')[0];
  const exact = list.find((v) => v.lang?.toLowerCase() === targetLocale);
  if (exact) return { voice: exact, usedFallback: info.tts === 'fallback', locale: exact.lang };

  const prefixMatch = list.find((v) => v.lang?.toLowerCase().startsWith(targetPrefix));
  if (prefixMatch) return { voice: prefixMatch, usedFallback: info.tts === 'fallback', locale: prefixMatch.lang };

  if (info.fallbackLocale) {
    const fb = info.fallbackLocale.toLowerCase();
    const fbPrefix = fb.split('-')[0];
    const fbVoice =
      list.find((v) => v.lang?.toLowerCase() === fb) ||
      list.find((v) => v.lang?.toLowerCase().startsWith(fbPrefix));
    if (fbVoice) return { voice: fbVoice, usedFallback: true, locale: fbVoice.lang };
  }
  return { voice: null, usedFallback: true, locale: info.locale };
}

export function cleanTextForSpeech(text) {
  return String(text || '')
    .replace(/[•*#`~_]/g, ' ')
    .replace(/\s+/g, ' ')
    .trim();
}

export function createBrowserRecognizer({ langCode, interimResults = true, onInterim, onFinal, onError, onEnd }) {
  if (_customProvider?.startRecognition) {
    return _customProvider.startRecognition({ langCode, interimResults, onInterim, onFinal, onError, onEnd });
  }
  if (typeof window === 'undefined') return null;
  const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SR) return null;

  const info = getVoiceCompatibility(langCode);
  const recognition = new SR();
  recognition.lang = info.locale;
  recognition.interimResults = interimResults;
  recognition.continuous = false;
  recognition.maxAlternatives = 1;

  recognition.onresult = (event) => {
    let interim = '';
    let finalText = '';
    for (let i = event.resultIndex; i < event.results.length; i += 1) {
      const piece = event.results[i]?.[0]?.transcript || '';
      if (event.results[i].isFinal) finalText += ` ${piece}`;
      else interim += ` ${piece}`;
    }
    if (interim.trim() && onInterim) onInterim(interim.trim());
    if (finalText.trim() && onFinal) onFinal(finalText.trim());
  };

  recognition.onerror = (evt) => {
    if (onError) onError(evt?.error || 'speech_error');
  };
  recognition.onend = () => {
    if (onEnd) onEnd();
  };
  return recognition;
}

export function stopAllSpeech() {
  if (_customProvider?.stop) {
    try {
      _customProvider.stop();
    } catch {
      // ignore
    }
  }
  if (typeof window !== 'undefined' && 'speechSynthesis' in window) {
    window.speechSynthesis.cancel();
  }
}

export function pauseSpeech() {
  if (typeof window !== 'undefined' && 'speechSynthesis' in window) {
    window.speechSynthesis.pause();
  }
}

export function resumeSpeech() {
  if (typeof window !== 'undefined' && 'speechSynthesis' in window) {
    window.speechSynthesis.resume();
  }
}

export function speakWithProvider({ text, langCode, rate = 0.95, muted = false, onStart, onEnd, onError }) {
  if (muted) return { supported: true, usedFallback: false, muted: true };
  if (_customProvider?.speak) {
    return _customProvider.speak({ text: cleanTextForSpeech(text), langCode, rate, onStart, onEnd, onError });
  }
  if (typeof window === 'undefined' || !('speechSynthesis' in window)) {
    return { supported: false, usedFallback: true, reason: 'no_speech_synthesis' };
  }

  window.speechSynthesis.cancel();
  const voices = window.speechSynthesis.getVoices();
  const match = findBestTtsVoice(voices, langCode);
  const utterance = new SpeechSynthesisUtterance(cleanTextForSpeech(text));
  utterance.lang = match.locale;
  if (match.voice) utterance.voice = match.voice;
  utterance.rate = Math.min(1.5, Math.max(0.65, Number(rate) || 0.95));
  utterance.onstart = () => onStart && onStart();
  utterance.onend = () => onEnd && onEnd();
  utterance.onerror = (e) => onError && onError(e);
  window.speechSynthesis.speak(utterance);

  return {
    supported: true,
    usedFallback: match.usedFallback,
    locale: match.locale,
    hasExactVoice: Boolean(match.voice),
  };
}
