"""Adapter that reuses cached live weather (Open-Meteo + Nominatim + wttr.in fallback)
along with the project's weather_service, weather_risk, and advice_engine modules.
"""

import sys
from typing import Any, Optional

from .config import PROJECT_ROOT

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import weather_service  # noqa: E402
import weather_risk  # noqa: E402
import advice_engine  # noqa: E402
from .phase3_services import fetch_5day_forecast  # noqa: E402


def _normalize_current_weather(payload: dict[str, Any]) -> dict[str, Any]:
    cur = payload.get("current") or {}
    code = cur.get("weather_code")
    desc = (
        weather_service.weather_description(code)
        if code is not None
        else (cur.get("description") or "🌤️ Variable weather")
    )
    rain_val = cur.get("rain")
    out = {
        "temperature": cur.get("temperature"),
        "humidity": cur.get("humidity"),
        "feels_like": cur.get("feels_like"),
        "precipitation": rain_val,
        "rain": rain_val,
        "wind_speed": cur.get("wind_speed"),
        "weather_code": code,
        "time": cur.get("time"),
        "description": desc,
        "source": payload.get("source"),
        "general_advice": weather_service.get_weather_advice(
            cur.get("temperature"),
            cur.get("humidity"),
            rain_val,
        ),
    }
    if payload.get("location"):
        out["location"] = payload["location"]
    return out


def fetch_location_and_weather(location_query: str) -> Optional[dict[str, Any]]:
    query = (location_query or "").strip()
    if not query:
        return None
    try:
        payload = fetch_5day_forecast(location=query, lang="en")
    except LookupError:
        return None
    return _normalize_current_weather(payload)


def fetch_weather_by_coords(latitude: float, longitude: float) -> dict[str, Any]:
    payload = fetch_5day_forecast(lat=latitude, lon=longitude, lang="en")
    return _normalize_current_weather(payload)


def compute_disease_risk(prediction_key: str, weather: Optional[dict[str, Any]]) -> dict[str, Any]:
    if not weather:
        return {"level": None, "score": None, "reasons": [], "message": None, "action_plan": []}

    risk = weather_risk.calculate_disease_risk(
        prediction_key,
        weather.get("temperature"),
        weather.get("humidity"),
        weather.get("rain"),
    )
    level = risk.get("level")
    message = weather_risk.get_risk_message(level)
    action_plan = advice_engine.get_farmer_advice(prediction_key, level)
    return {
        "level": level,
        "score": risk.get("score"),
        "reasons": risk.get("reasons", []),
        "message": message,
        "action_plan": action_plan,
    }
