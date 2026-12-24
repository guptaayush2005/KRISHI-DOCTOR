"""Optional cached regional-language report translator using Google Gemini API.

When GEMINI_API_KEY is configured, dynamically translates disease report guidance
into any of the 12 supported Indian languages (Bhojpuri, Punjabi, Marathi, Gujarati,
Bengali, Tamil, Telugu, Kannada, Malayalam, Odia) and caches the result in memory.
When not configured, returns the original report safely without failing.
"""

import json
import threading
from typing import Any
import requests

from .config import GEMINI_API_KEY, GEMINI_MODEL, SUPPORTED_LANGUAGES

LANG_NAMES = {item["code"]: item["name"] for item in SUPPORTED_LANGUAGES}
_cache_lock = threading.Lock()
_report_cache: dict[tuple[str, str], dict[str, Any]] = {}


def maybe_translate_report(prediction_key: str, lang: str, report: dict[str, Any]) -> dict[str, Any]:
    if lang in {"hi", "en"} or not GEMINI_API_KEY or not prediction_key:
        return report

    cache_key = (prediction_key, lang)
    with _cache_lock:
        cached = _report_cache.get(cache_key)
        if cached:
            return {**report, **cached, "translation_source": "gemini_cached"}

    target_name = LANG_NAMES.get(lang, lang)
    payload_fields = {
        "summary": report.get("summary", ""),
        "symptoms": report.get("symptoms", []),
        "causes": report.get("causes", []),
        "organic_treatments": report.get("organic_treatments", []),
        "chemical_treatments": report.get("chemical_treatments", []),
        "irrigation": report.get("irrigation", []),
        "prevention": report.get("prevention", []),
        "follow_up": report.get("follow_up", []),
        "precautions": report.get("precautions", []),
    }
    prompt = (
        f"Translate the following agricultural disease report JSON values into simple, "
        f"farmer-friendly {target_name}. Preserve the exact JSON keys and array structure. "
        f"Return ONLY valid JSON with no markdown fences.\n\n{json.dumps(payload_fields, ensure_ascii=False)}"
    )
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent"
    try:
        resp = requests.post(
            url,
            params={"key": GEMINI_API_KEY},
            json={
                "contents": [{"parts": [{"text": prompt}]}],
                "generationConfig": {"temperature": 0.2, "maxOutputTokens": 1200},
            },
            timeout=15,
        )
        resp.raise_for_status()
        text = (
            resp.json()
            .get("candidates", [{}])[0]
            .get("content", {})
            .get("parts", [{}])[0]
            .get("text", "")
            .strip()
        )
        if text.startswith("```"):
            text = text.split("\n", 1)[-1].rsplit("```", 1)[0].strip()
        translated = json.loads(text)
        if isinstance(translated, dict) and "summary" in translated:
            with _cache_lock:
                _report_cache[cache_key] = translated
            return {**report, **translated, "translation_source": "gemini"}
    except Exception:
        pass
    return report
