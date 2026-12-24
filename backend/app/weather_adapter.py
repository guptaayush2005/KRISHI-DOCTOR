"""Adapter that reuses the project's existing weather_service, weather_risk, and advice_engine modules."""

import sys
from pathlib import Path
from typing import Any, Optional

from .config import PROJECT_ROOT

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import weather_service  # noqa: E402
import weather_risk  # noqa: E402
import advice_engine  # noqa: E402


def fetch_location_and_weather(location_query: str) -> Optional[dict[str, Any]]:
    query = (location_query or "").strip()
    if not query:
        return None
    location = weather_service.get_location(query)
    if not location:
        return None
    weather = weather_service.get_weather(location["latitude"], location["longitude"])
    weather["description"] = weather_service.weather_description(weather.get("weather_code"))
    weather["location"] = location
    weather["general_advice"] = weather_service.get_weather_advice(
        weather.get("temperature"),
        weather.get("humidity"),
        weather.get("rain"),
    )
    return weather


def fetch_weather_by_coords(latitude: float, longitude: float) -> dict[str, Any]:
    weather = weather_service.get_weather(latitude, longitude)
    weather["description"] = weather_service.weather_description(weather.get("weather_code"))
    weather["general_advice"] = weather_service.get_weather_advice(
        weather.get("temperature"),
        weather.get("humidity"),
        weather.get("rain"),
    )
    return weather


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
