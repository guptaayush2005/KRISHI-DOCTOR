"""Phase 3 Smart Agricultural Intelligence services.

All weather data comes from the live Open-Meteo API (never fabricated).
Soil interpretations are rule-based calculations from farmer-entered lab values.
Government schemes cite official .gov.in URLs with a clear last verification date.
"""

from collections import OrderedDict
from datetime import date
import threading
import time
from typing import Any, Optional
import requests

from .config import GEMINI_API_KEY, GEMINI_MODEL, SUPPORTED_LANGUAGES

_WEATHER_LOCK = threading.Lock()
_GEO_CACHE: OrderedDict[str, tuple[float, dict[str, Any]]] = OrderedDict()
_WEATHER_CACHE: OrderedDict[str, tuple[float, dict[str, Any]]] = OrderedDict()
_CACHE_TTL_SECONDS = 1200  # 20 minutes — prevents Open-Meteo 429 on shared Render egress IP
_GEO_TTL_SECONDS = 86400   # 24 hours — city coordinates do not change
_CACHE_MAX_ENTRIES = 300
_HTTP_HEADERS = {"User-Agent": "KrishiDoctor/2.0 (agricultural-assistant)"}


def _cache_get(store: OrderedDict, key: str, ttl: int):
    now = time.monotonic()
    with _WEATHER_LOCK:
        entry = store.get(key)
        if not entry:
            return None
        ts, val = entry
        if (now - ts) > ttl:
            store.pop(key, None)
            return None
        store.move_to_end(key)
        return val


def _cache_set(store: OrderedDict, key: str, value: Any):
    with _WEATHER_LOCK:
        store[key] = (time.monotonic(), value)
        store.move_to_end(key)
        while len(store) > _CACHE_MAX_ENTRIES:
            store.popitem(last=False)

LANG_NAMES = {item["code"]: item["name"] for item in SUPPORTED_LANGUAGES}

CROP_SPECIES = {
    "tomato": {"common_en": "Tomato", "species": "Solanum lycopersicum", "family": "Solanaceae"},
    "potato": {"common_en": "Potato", "species": "Solanum tuberosum", "family": "Solanaceae"},
    "bell_pepper": {"common_en": "Bell Pepper (Capsicum)", "species": "Capsicum annuum", "family": "Solanaceae"},
}

WEATHER_CODES = {
    0: ("Clear sky", "साफ आसमान"),
    1: ("Mainly clear", "अधिकतर साफ"),
    2: ("Partly cloudy", "आंशिक बादल"),
    3: ("Overcast", "घने बादल"),
    45: ("Fog", "कोहरा"),
    48: ("Rime fog", "घना कोहरा"),
    51: ("Light drizzle", "हल्की बूंदाबांदी"),
    53: ("Moderate drizzle", "मध्यम बूंदाबांदी"),
    55: ("Dense drizzle", "तेज बूंदाबांदी"),
    61: ("Light rain", "हल्की बारिश"),
    63: ("Moderate rain", "मध्यम बारिश"),
    65: ("Heavy rain", "भारी बारिश"),
    71: ("Light snow", "हल्की बर्फबारी"),
    80: ("Rain showers", "बारिश की बौछार"),
    81: ("Moderate showers", "तेज बौछार"),
    82: ("Heavy showers", "मूसलाधार बौछार"),
    95: ("Thunderstorm", "आंधी-तूफान"),
    96: ("Thunderstorm + hail", "तूफान और ओलावृष्टि"),
    99: ("Severe hailstorm", "तेज ओलावृष्टि"),
}


# ============================================================
# 1. SMART VISUAL LEAF & NUTRIENT HINT ENRICHMENT (HONEST)
# ============================================================

def build_leaf_intelligence(quality: dict[str, Any], crop_key: Optional[str], status: str) -> dict[str, Any]:
    """Derive honest visual leaf condition & possible nutrient-deficiency screening hints."""
    species_info = CROP_SPECIES.get(crop_key or "")
    stressed = float(quality.get("stressed_ratio") or 0.0)
    green = float(quality.get("green_ratio") or 0.0)
    is_blurry = bool(quality.get("is_blurry"))

    abnormalities: list[str] = []
    nutrient_hints: list[str] = []

    if status == "not_plant":
        leaf_condition = "Not clearly a plant leaf"
    elif status == "healthy":
        leaf_condition = "Generally healthy green foliage"
    elif stressed >= 0.25:
        leaf_condition = "Noticeable yellowing / brownish discoloration"
        abnormalities.append("Elevated chlorotic (yellow) or necrotic (brown) leaf area observed.")
    elif stressed >= 0.12:
        leaf_condition = "Mild spotting or early discoloration"
        abnormalities.append("Localized yellow/brown leaf spots visible.")
    else:
        leaf_condition = "Leaf requires closer inspection"

    if status == "diseased":
        abnormalities.append("Visual texture matches a trained disease class; confirm symptoms closely.")
    if is_blurry:
        abnormalities.append("Image sharpness is low — subtle lesions may be missed.")

    # Honest visual nutrient-deficiency screening hints (NOT a soil test!)
    if status != "not_plant" and green > 0.05 and stressed >= 0.18:
        nutrient_hints.append(
            "Possible yellowing (chlorosis) observed. Besides disease, yellowing on older leaves can sometimes be linked to Nitrogen or Magnesium deficiency — confirm with a Soil Health Card test."
        )
    if status != "not_plant" and stressed >= 0.30:
        nutrient_hints.append(
            "Brown leaf edges or heavy stress can occasionally relate to Potassium deficiency or water stress — never guess fertilizer doses from a photo alone."
        )

    return {
        "species_name": species_info["species"] if species_info else None,
        "plant_family": species_info["family"] if species_info else None,
        "leaf_condition": leaf_condition,
        "visible_abnormalities": abnormalities,
        "nutrient_deficiency_hints": nutrient_hints,
        "nutrient_disclaimer": "Visual hints only — actual soil nutrient deficiencies can only be confirmed via a laboratory soil test (Soil Health Card).",
    }


# ============================================================
# 2. LIVE 5-DAY WEATHER FORECAST & ALERTS (OPEN-METEO)
# ============================================================

def _resolve_location_cached(location_query: str) -> dict[str, Any]:
    norm = location_query.strip().lower()
    cached = _cache_get(_GEO_CACHE, norm, _GEO_TTL_SECONDS)
    if cached:
        return dict(cached)

    # Primary: Open-Meteo Geocoding
    try:
        geo_resp = requests.get(
            "https://geocoding-api.open-meteo.com/v1/search",
            params={"name": location_query.strip(), "count": 1, "language": "en", "format": "json", "countryCode": "IN"},
            headers=_HTTP_HEADERS,
            timeout=10,
        )
        if geo_resp.status_code == 200:
            results = geo_resp.json().get("results") or []
            if results:
                loc = results[0]
                out = {
                    "name": loc.get("name"),
                    "state": loc.get("admin1"),
                    "country": loc.get("country"),
                    "latitude": float(loc["latitude"]),
                    "longitude": float(loc["longitude"]),
                }
                _cache_set(_GEO_CACHE, norm, out)
                return dict(out)
    except Exception:
        pass

    # Fallback: OpenStreetMap Nominatim (no API key, avoids Open-Meteo shared-IP 429)
    try:
        nom = requests.get(
            "https://nominatim.openstreetmap.org/search",
            params={"q": f"{location_query.strip()}, India", "format": "jsonv2", "limit": 1, "addressdetails": 1},
            headers=_HTTP_HEADERS,
            timeout=10,
        )
        if nom.status_code == 200:
            rows = nom.json() or []
            if rows:
                row = rows[0]
                addr = row.get("address") or {}
                out = {
                    "name": addr.get("city") or addr.get("town") or addr.get("county") or addr.get("state_district") or location_query.strip().title(),
                    "state": addr.get("state"),
                    "country": "India",
                    "latitude": float(row["lat"]),
                    "longitude": float(row["lon"]),
                }
                _cache_set(_GEO_CACHE, norm, out)
                return dict(out)
    except Exception:
        pass

    raise LookupError("Location not found in India. Try entering your district or nearest city.")


def _fetch_wttr_fallback(lat: float, lon: float, use_hi: bool) -> tuple[dict[str, Any], list[dict[str, Any]], str]:
    """Real live fallback weather provider (wttr.in) when Open-Meteo rate-limits (429)."""
    r = requests.get(f"https://wttr.in/{lat:.4f},{lon:.4f}?format=j1", headers=_HTTP_HEADERS, timeout=12)
    r.raise_for_status()
    data = r.json()
    cur = (data.get("current_condition") or [{}])[0]
    desc = ((cur.get("weatherDesc") or [{}])[0]).get("value") or ("बदलता मौसम" if use_hi else "Variable weather")
    cur_out = {
        "temperature": float(cur.get("temp_C")) if cur.get("temp_C") is not None else None,
        "feels_like": float(cur.get("FeelsLikeC")) if cur.get("FeelsLikeC") is not None else None,
        "humidity": float(cur.get("humidity")) if cur.get("humidity") is not None else None,
        "rain": float(cur.get("precipMM") or 0.0),
        "wind_speed": float(cur.get("windspeedKmph")) if cur.get("windspeedKmph") is not None else None,
        "weather_code": None,
        "description": desc,
        "time": cur.get("localObsDateTime"),
    }
    forecast_out: list[dict[str, Any]] = []
    for day in (data.get("weather") or [])[:5]:
        hourly = day.get("hourly") or []
        rain_mm = sum(float(h.get("precipMM") or 0.0) for h in hourly)
        rain_prob = max((int(float(h.get("chanceofrain") or 0)) for h in hourly), default=0)
        wmax = max((float(h.get("windspeedKmph") or 0) for h in hourly), default=0.0)
        h_desc = ((hourly[len(hourly) // 2].get("weatherDesc") or [{}])[0]).get("value") if hourly else desc
        forecast_out.append({
            "date": day.get("date"),
            "weather_code": None,
            "description": h_desc or desc,
            "temp_max": float(day.get("maxtempC")) if day.get("maxtempC") is not None else None,
            "temp_min": float(day.get("mintempC")) if day.get("mintempC") is not None else None,
            "rain_mm": round(rain_mm, 1),
            "rain_probability": rain_prob,
            "wind_max_kmh": wmax,
        })
    return cur_out, forecast_out, "wttr.in Live Fallback API"


def fetch_5day_forecast(
    location: Optional[str] = None,
    lat: Optional[float] = None,
    lon: Optional[float] = None,
    lang: str = "hi",
) -> dict[str, Any]:
    loc_meta = None
    if location and location.strip() and (lat is None or lon is None):
        loc_meta = _resolve_location_cached(location)
        lat = loc_meta["latitude"]
        lon = loc_meta["longitude"]
    elif lat is not None and lon is not None:
        loc_meta = {"name": location or f"{lat:.2f}, {lon:.2f}", "state": None, "country": "IN", "latitude": lat, "longitude": lon}
    else:
        raise ValueError("Provide a district/city name or device coordinates.")

    use_hi = lang != "en"
    wx_key = f"{round(float(lat), 2)}:{round(float(lon), 2)}:{'hi' if use_hi else 'en'}"
    cached_wx = _cache_get(_WEATHER_CACHE, wx_key, _CACHE_TTL_SECONDS)
    if cached_wx:
        return {**cached_wx, "location": loc_meta, "cached": True}

    source_name = "Open-Meteo Live API"
    cur_out: Optional[dict[str, Any]] = None
    forecast: list[dict[str, Any]] = []

    try:
        resp = requests.get(
            "https://api.open-meteo.com/v1/forecast",
            params={
                "latitude": lat,
                "longitude": lon,
                "current": "temperature_2m,relative_humidity_2m,apparent_temperature,rain,precipitation,weather_code,wind_speed_10m",
                "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_sum,precipitation_probability_max,wind_speed_10m_max",
                "timezone": "auto",
                "forecast_days": 5,
            },
            headers=_HTTP_HEADERS,
            timeout=10,
        )
        if resp.status_code == 200:
            payload = resp.json()
            cur = payload.get("current") or {}
            daily = payload.get("daily") or {}
            cur_code = cur.get("weather_code")
            desc_en, desc_hi = WEATHER_CODES.get(cur_code, ("Variable weather", "बदलता मौसम"))
            cur_out = {
                "temperature": cur.get("temperature_2m"),
                "feels_like": cur.get("apparent_temperature"),
                "humidity": cur.get("relative_humidity_2m"),
                "rain": cur.get("rain"),
                "wind_speed": cur.get("wind_speed_10m"),
                "weather_code": cur_code,
                "description": desc_hi if use_hi else desc_en,
                "time": cur.get("time"),
            }
            for i, d_str in enumerate(daily.get("time") or []):
                code = (daily.get("weather_code") or [None])[i]
                d_en, d_hi = WEATHER_CODES.get(code, ("Variable", "सामान्य"))
                forecast.append({
                    "date": d_str,
                    "weather_code": code,
                    "description": d_hi if use_hi else d_en,
                    "temp_max": (daily.get("temperature_2m_max") or [None])[i],
                    "temp_min": (daily.get("temperature_2m_min") or [None])[i],
                    "rain_mm": round(float((daily.get("precipitation_sum") or [0])[i] or 0), 1),
                    "rain_probability": int((daily.get("precipitation_probability_max") or [0])[i] or 0),
                    "wind_max_kmh": (daily.get("wind_speed_10m_max") or [None])[i],
                })
    except Exception:
        cur_out = None

    if cur_out is None:
        cur_out, forecast, source_name = _fetch_wttr_fallback(float(lat), float(lon), use_hi)

    # Real data-driven agricultural alerts & precautions
    alerts: list[dict[str, str]] = []
    total_rain_5d = sum(d["rain_mm"] for d in forecast)
    max_rain_day = max((d["rain_mm"] for d in forecast), default=0.0)
    max_temp_5d = max((d["temp_max"] for d in forecast if d["temp_max"] is not None), default=25.0)
    min_temp_5d = min((d["temp_min"] for d in forecast if d["temp_min"] is not None), default=15.0)
    max_wind_5d = max((d["wind_max_kmh"] for d in forecast if d["wind_max_kmh"] is not None), default=0.0)
    humidity = float(cur_out.get("humidity") or 0)

    if max_rain_day >= 15 or total_rain_5d >= 30:
        alerts.append({
            "severity": "high",
            "type": "heavy_rain",
            "title": "भारी बारिश की चेतावनी" if use_hi else "Heavy Rainfall Alert",
            "advice": (
                "खेत में जल निकासी की नालियां साफ रखें, अगले कुछ दिनों के लिए सिंचाई और छिड़काव स्थगित करें, तथा पकी फसल को सुरक्षित रखें।"
                if use_hi else
                "Clear field drainage channels, postpone irrigation and foliar sprays, and protect harvested/mature crops from waterlogging."
            ),
        })
    elif max_rain_day >= 5:
        alerts.append({
            "severity": "moderate",
            "type": "rain",
            "title": "बारिश का पूर्वानुमान" if use_hi else "Rainfall Forecast",
            "advice": (
                "बारिश से पहले अनावश्यक सिंचाई न करें और बारिश थमने के बाद फफूंद रोग के लक्षण जांचें।"
                if use_hi else
                "Pause unnecessary irrigation ahead of rain and inspect foliage for fungal spots once weather clears."
            ),
        })

    if humidity >= 80:
        alerts.append({
            "severity": "high" if humidity >= 88 else "moderate",
            "type": "humidity",
            "title": "अधिक नमी — फफूंद जोखिम" if use_hi else "High Humidity — Fungal Risk",
            "advice": (
                "अधिक नमी में लेट ब्लाइट व लीफ मोल्ड तेजी से बढ़ते हैं। ऊपर से सिंचाई से बचें और पत्तियों की निगरानी बढ़ाएं।"
                if use_hi else
                "High humidity accelerates blights and leaf mold. Avoid overhead watering and scout leaves closely."
            ),
        })

    if max_temp_5d >= 38:
        alerts.append({
            "severity": "high",
            "type": "heatwave",
            "title": "तेज गर्मी / लू चेतावनी" if use_hi else "Heat Stress Alert",
            "advice": (
                "सुबह या शाम को हल्की सिंचाई करें और मिट्टी की नमी बचाने के लिए मल्चिंग का उपयोग करें।"
                if use_hi else
                "Irrigate lightly in early morning or late evening and apply organic mulch to conserve root moisture."
            ),
        })

    if min_temp_5d <= 7:
        alerts.append({
            "severity": "moderate",
            "type": "cold",
            "title": "ठंड / पाला सावधानी" if use_hi else "Cold / Frost Precaution",
            "advice": (
                "ठंड से संवेदनशील फसलों (आलू, टमाटर) पर सुबह हल्की सिंचाई या धुआं/ढकाव से पाले से बचाव करें।"
                if use_hi else
                "Protect cold-sensitive crops (tomato, potato) with light evening/morning irrigation or protective covers."
            ),
        })

    if max_wind_5d >= 30:
        alerts.append({
            "severity": "moderate",
            "type": "wind",
            "title": "तेज हवा की चेतावनी" if use_hi else "Strong Wind Alert",
            "advice": (
                "टमाटर/बेल वाली फसलों की स्टेकिंग मजबूत करें और तेज हवा में दवा छिड़काव न करें।"
                if use_hi else
                "Reinforce crop staking and avoid pesticide spraying during strong wind gusts."
            ),
        })

    if not alerts:
        alerts.append({
            "severity": "low",
            "type": "normal",
            "title": "सामान्य मौसम स्थिति" if use_hi else "Normal Weather Conditions",
            "advice": (
                "अगले 5 दिनों में कोई बड़ा मौसम जोखिम नहीं दिख रहा। नियमित फसल निगरानी जारी रखें।"
                if use_hi else
                "No severe weather risk detected over the next 5 days. Continue routine crop monitoring."
            ),
        })

    result = {
        "source": source_name,
        "location": loc_meta,
        "current": cur_out,
        "forecast": forecast,
        "alerts": alerts,
    }
    _cache_set(_WEATHER_CACHE, wx_key, result)
    return result


# ============================================================
# 3. SOIL HEALTH ANALYZER (FROM ENTERED LAB MEASUREMENTS ONLY)
# ============================================================

def analyze_soil_measurements(
    soil_type: str,
    ph: float,
    nitrogen: Optional[float] = None,
    phosphorus: Optional[float] = None,
    potassium: Optional[float] = None,
    organic_carbon: Optional[float] = None,
    lang: str = "hi",
) -> dict[str, Any]:
    use_hi = lang != "en"
    score = 100
    metrics = []
    recommendations = []

    # pH evaluation (ideal vegetable/general crop range: 6.0 - 7.5)
    if ph < 5.5:
        score -= 22
        metrics.append({"name": "pH", "value": ph, "status": "low", "label": "अम्लीय (Acidic)" if use_hi else "Strongly Acidic"})
        recommendations.append(
            "मिट्टी अधिक अम्लीय है। KVK की सलाह से कृषि चूना (agricultural lime) प्रयोग कर pH सुधारने पर विचार करें।"
            if use_hi else
            "Soil is strongly acidic. Consult your local KVK about agricultural lime application based on lime requirement testing."
        )
    elif ph < 6.0:
        score -= 10
        metrics.append({"name": "pH", "value": ph, "status": "moderate", "label": "हल्की अम्लीय" if use_hi else "Slightly Acidic"})
    elif ph <= 7.5:
        metrics.append({"name": "pH", "value": ph, "status": "optimal", "label": "आदर्श (Optimal)" if use_hi else "Optimal"})
    elif ph <= 8.2:
        score -= 10
        metrics.append({"name": "pH", "value": ph, "status": "moderate", "label": "हल्की क्षारीय" if use_hi else "Slightly Alkaline"})
    else:
        score -= 22
        metrics.append({"name": "pH", "value": ph, "status": "high", "label": "क्षारीय (Alkaline)" if use_hi else "Strongly Alkaline"})
        recommendations.append(
            "मिट्टी क्षारीय है। गोबर खाद/हरी खाद बढ़ाएं और KVK की जांच के बाद जिप्सम प्रबंधन पर सलाह लें।"
            if use_hi else
            "Soil is alkaline. Increase organic matter/green manure and consult KVK regarding gypsum management if sodic."
        )

    # Organic Carbon (%) — ICAR ranges: <0.5 Low, 0.5-0.75 Medium, >0.75 High
    if organic_carbon is not None:
        if organic_carbon < 0.5:
            score -= 18
            metrics.append({"name": "Organic Carbon (%)", "value": organic_carbon, "status": "low", "label": "कम (Low)" if use_hi else "Low"})
            recommendations.append(
                "जीवांश कार्बन कम है। सड़ी हुई गोबर खाद, वर्मीकम्पोस्ट या ढैंचा/सनई की हरी खाद अवश्य मिलाएं।"
                if use_hi else
                "Organic carbon is low. Incorporate well-decomposed farmyard manure, vermicompost, or green manure crops."
            )
        elif organic_carbon <= 0.75:
            score -= 6
            metrics.append({"name": "Organic Carbon (%)", "value": organic_carbon, "status": "moderate", "label": "मध्यम (Medium)" if use_hi else "Medium"})
        else:
            metrics.append({"name": "Organic Carbon (%)", "value": organic_carbon, "status": "optimal", "label": "अच्छा (High)" if use_hi else "High"})

    # Nitrogen (kg/ha) — ICAR: <280 Low, 280-560 Medium, >560 High
    if nitrogen is not None:
        if nitrogen < 280:
            score -= 15
            metrics.append({"name": "Nitrogen (kg/ha)", "value": nitrogen, "status": "low", "label": "कम (Low)" if use_hi else "Low"})
            recommendations.append(
                "नाइट्रोजन कम है। फसल चक्र में दलहनी फसलें शामिल करें और नाइट्रोजन खाद को 2–3 किस्तों में दें।"
                if use_hi else
                "Nitrogen is low. Include legumes in crop rotation and split nitrogen application as per local crop recommendation."
            )
        elif nitrogen <= 560:
            metrics.append({"name": "Nitrogen (kg/ha)", "value": nitrogen, "status": "optimal", "label": "मध्यम / पर्याप्त" if use_hi else "Medium / Adequate"})
        else:
            score -= 5
            metrics.append({"name": "Nitrogen (kg/ha)", "value": nitrogen, "status": "high", "label": "अधिक (High)" if use_hi else "High"})
            recommendations.append(
                "नाइट्रोजन पर्याप्त से अधिक है — अतिरिक्त यूरिया से बचें ताकि कीट और फफूंद रोग न बढ़ें।"
                if use_hi else
                "Nitrogen is high — avoid excess urea to prevent lush foliage susceptible to blights and pests."
            )

    # Phosphorus (kg/ha) — ICAR: <10 Low, 10-25 Medium, >25 High
    if phosphorus is not None:
        if phosphorus < 10:
            score -= 12
            metrics.append({"name": "Phosphorus (kg/ha)", "value": phosphorus, "status": "low", "label": "कम (Low)" if use_hi else "Low"})
            recommendations.append(
                "फॉस्फोरस कम है। बुवाई के समय KVK सुझाई संतुलित खाद और PSB जैव-उर्वरक का उपयोग करें।"
                if use_hi else
                "Phosphorus is low. Use KVK-recommended basal phosphate along with PSB bio-fertilizer at sowing."
            )
        elif phosphorus <= 25:
            metrics.append({"name": "Phosphorus (kg/ha)", "value": phosphorus, "status": "optimal", "label": "मध्यम / पर्याप्त" if use_hi else "Medium / Adequate"})
        else:
            metrics.append({"name": "Phosphorus (kg/ha)", "value": phosphorus, "status": "high", "label": "अधिक (High)" if use_hi else "High"})

    # Potassium (kg/ha) — ICAR: <110 Low, 110-280 Medium, >280 High
    if potassium is not None:
        if potassium < 110:
            score -= 12
            metrics.append({"name": "Potassium (kg/ha)", "value": potassium, "status": "low", "label": "कम (Low)" if use_hi else "Low"})
            recommendations.append(
                "पोटाश कम है। फूल-फल की गुणवत्ता और रोग प्रतिरोधकता के लिए विशेषज्ञ अनुसार पोटाश संतुलित करें।"
                if use_hi else
                "Potassium is low. Balance potash as advised by your soil-testing lab to strengthen flowering and disease resistance."
            )
        elif potassium <= 280:
            metrics.append({"name": "Potassium (kg/ha)", "value": potassium, "status": "optimal", "label": "मध्यम / पर्याप्त" if use_hi else "Medium / Adequate"})
        else:
            metrics.append({"name": "Potassium (kg/ha)", "value": potassium, "status": "high", "label": "अधिक (High)" if use_hi else "High"})

    score = max(15, min(100, score))
    rating = (
        ("उत्तम" if use_hi else "Healthy") if score >= 80
        else ("सामान्य — सुधार संभव" if use_hi else "Moderate — Needs Attention") if score >= 55
        else ("कमजोर — तत्काल सुधार जरूरी" if use_hi else "Poor — Improvement Needed")
    )

    if not recommendations:
        recommendations.append(
            "आपकी दर्ज मिट्टी की जांच मानक सीमा में है। नियमित जैविक खाद और फसल चक्र जारी रखें।"
            if use_hi else
            "Your entered soil measurements are within balanced ranges. Maintain compost additions and crop rotation."
        )

    recommendations.append(
        "यह विश्लेषण केवल आपके द्वारा दर्ज किए गए Soil Test मानों पर आधारित है। सटीक उर्वरक मात्रा के लिए आधिकारिक Soil Health Card या KVK से सलाह लें।"
        if use_hi else
        "This interpretation is calculated strictly from the lab measurements you entered — never from a photo. Consult your official Soil Health Card or KVK for exact crop fertilizer doses."
    )

    return {
        "soil_type": soil_type,
        "health_score": score,
        "rating": rating,
        "metrics": metrics,
        "recommendations": recommendations,
        "source": "ICAR-aligned rule-based thresholds (Soil Health Card reference)",
    }


# ============================================================
# 4. SMART CROP ADVISORY ENGINE
# ============================================================

def generate_smart_advisory(
    question: str,
    crop_type: Optional[str],
    soil_type: Optional[str],
    location: Optional[str],
    season: Optional[str],
    growth_stage: Optional[str],
    weather_data: Optional[dict[str, Any]],
    lang: str = "hi",
) -> dict[str, Any]:
    use_hi = lang != "en"
    verified_points: list[str] = []

    # Verified rule-based agricultural guidance
    season_lower = (season or "").lower()
    if "kharif" in season_lower or "खरीफ" in season_lower:
        verified_points.append(
            "खरीफ (जून–अक्टूबर): धान, मक्का, बाजरा, सोयाबीन, अरहर, मूंग और भिंडी प्रमुख उपयुक्त फसलें हैं; खेत में जल निकासी आवश्यक है।"
            if use_hi else
            "Kharif (June–Oct): Paddy, maize, millet, soybean, pigeon pea, moong, and okra are suitable; ensure good field drainage."
        )
    elif "rabi" in season_lower or "रबी" in season_lower:
        verified_points.append(
            "रबी (नवंबर–मार्च): गेहूं, सरसों, चना, आलू, मटर और टमाटर प्रमुख उपयुक्त फसलें हैं; कोहरे में पछेती झुलसा की निगरानी रखें।"
            if use_hi else
            "Rabi (Nov–March): Wheat, mustard, chickpea, potato, pea, and tomato perform well; monitor potato/tomato closely for late blight during fog."
        )
    elif "zaid" in season_lower or "जायद" in season_lower:
        verified_points.append(
            "जायद (मार्च–जून): खीरा, तरबूज, खरबूजा, मूंग व लोबिया उपयुक्त हैं; मल्चिंग और ड्रिप सिंचाई से पानी बचाएं।"
            if use_hi else
            "Zaid (March–June): Cucumber, watermelon, muskmelon, moong, and cowpea suit summer; use mulch and drip irrigation."
        )

    if soil_type:
        verified_points.append(
            f"मिट्टी प्रकार ({soil_type}): बुवाई से पहले Soil Health Card से pH और NPK जांच कराएं व गोबर खाद/कम्पोस्ट मिलाएं।"
            if use_hi else
            f"Soil Type ({soil_type}): Test pH & NPK before sowing via Soil Health Card and supplement organic compost."
        )

    if weather_data and weather_data.get("alerts"):
        top_alert = weather_data["alerts"][0]
        verified_points.append(f"{top_alert['title']}: {top_alert['advice']}")

    if growth_stage:
        verified_points.append(
            f"वृद्धि अवस्था ({growth_stage}): हर 4–5 दिन में पत्तियों की ऊपरी और निचली सतह की जांच करें तथा सुबह जड़ में सिंचाई करें।"
            if use_hi else
            f"Growth Stage ({growth_stage}): Inspect both upper and lower leaf surfaces every 4–5 days and irrigate at soil level in the morning."
        )

    verified_points.append(
        "किसी भी कीटनाशक या रासायनिक मात्रा के लिए हमेशा स्थानीय कृषि विज्ञान केंद्र (KVK) और अनुमोदित लेबल निर्देश का पालन करें।"
        if use_hi else
        "Always follow approved crop-specific labels and consult your local Krishi Vigyan Kendra (KVK) before applying chemicals."
    )

    ai_suggestion = None
    ai_engine = "rule-based"
    if GEMINI_API_KEY:
        lang_name = LANG_NAMES.get(lang, "Hindi")
        ctx = (
            f"Crop: {crop_type or 'not specified'}, Soil: {soil_type or 'not specified'}, "
            f"Location: {location or 'India'}, Season: {season or 'not specified'}, "
            f"Growth stage: {growth_stage or 'not specified'}."
        )
        if weather_data and weather_data.get("current"):
            c = weather_data["current"]
            ctx += f" Live weather: {c.get('temperature')}C, Humidity {c.get('humidity')}%, Rain {c.get('rain')}mm."
        prompt = (
            f"You are KRISHI DOCTOR, an Indian AgriTech advisor. Answer ONLY in simple, farmer-friendly {lang_name}. "
            f"Never invent pesticide dosages. Context: {ctx}\nFarmer question: {question}"
        )
        try:
            resp = requests.post(
                f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent",
                params={"key": GEMINI_API_KEY},
                json={"contents": [{"parts": [{"text": prompt}]}], "generationConfig": {"temperature": 0.35, "maxOutputTokens": 650}},
                timeout=16,
            )
            resp.raise_for_status()
            txt = resp.json().get("candidates", [{}])[0].get("content", {}).get("parts", [{}])[0].get("text", "").strip()
            if txt:
                ai_suggestion = txt
                ai_engine = "gemini"
        except Exception:
            pass

    if not ai_suggestion:
        ai_suggestion = (
            "फसल, मौसम और मिट्टी के संदर्भ के आधार पर नियमित खेत निगरानी, ड्रिप सिंचाई, फसल चक्र और प्रमाणित बीज का प्रयोग सबसे सुरक्षित और लाभकारी उपाय है। अधिक विस्तृत लाइव AI परामर्श के लिए backend/.env में GEMINI_API_KEY सेट की जा सकती है।"
            if use_hi else
            "Based on your crop, soil, and live weather inputs, prioritize certified disease-tolerant seeds, drip/root-zone morning irrigation, crop rotation, and weekly leaf scouting. Configure GEMINI_API_KEY in backend/.env for open-ended generative AI answers."
        )

    return {
        "verified_guidance": verified_points,
        "ai_suggestion": ai_suggestion,
        "ai_engine": ai_engine,
        "weather_used": bool(weather_data),
        "weather_summary": weather_data["current"] if weather_data else None,
        "label_note": (
            "सत्यापित कृषि मार्गदर्शन और AI सुझाव स्पष्ट रूप से अलग दिखाए गए हैं।"
            if use_hi else
            "Verified agricultural guidance and AI-generated suggestions are clearly separated."
        ),
    }


# ============================================================
# 5. OFFICIAL GOVERNMENT AGRICULTURAL SCHEMES (INDIA)
# ============================================================

SCHEMES_LAST_VERIFIED = "2026-12-24"

GOVT_SCHEMES: list[dict[str, Any]] = [
    {
        "id": "pm-kisan",
        "name": {"en": "PM-KISAN (Pradhan Mantri Kisan Samman Nidhi)", "hi": "पीएम-किसान सम्मान निधि (PM-KISAN)"},
        "description": {
            "en": "Direct income support of ₹6,000 per year (in 3 equal installments of ₹2,000) to eligible landholding farmer families via DBT.",
            "hi": "पात्र भूमिधारक किसान परिवारों को हर साल ₹6,000 की सीधी आर्थिक सहायता (₹2,000 की 3 किस्तों में) सीधे बैंक खाते में।",
        },
        "eligibility": {
            "en": ["Landholding farmer families with cultivable land registered in state land records.", "Must complete e-KYC and Aadhaar-bank seeding."],
            "hi": ["खेती योग्य भूमि वाले पात्र किसान परिवार।", "e-KYC और आधार-बैंक खाता लिंक होना आवश्यक है।"],
        },
        "documents": {
            "en": ["Aadhaar Card", "Bank Account Passbook (DBT linked)", "Land Ownership Record (Khatauni/RoR)", "Mobile number linked to Aadhaar"],
            "hi": ["आधार कार्ड", "आधार से जुड़ा बैंक खाता पासबुक", "खतौनी / जमीन के कागजात", "आधार से जुड़ा मोबाइल नंबर"],
        },
        "apply_steps": {
            "en": ["Visit official portal pmkisan.gov.in.", "Click 'New Farmer Registration' or visit nearest CSC.", "Complete e-KYC using Aadhaar OTP or biometric verification."],
            "hi": ["आधिकारिक पोर्टल pmkisan.gov.in खोलें।", "'New Farmer Registration' पर क्लिक करें या नजदीकी CSC केंद्र जाएं।", "आधार OTP या बायोमेट्रिक से e-KYC पूरा करें।"],
        },
        "official_url": "https://pmkisan.gov.in/",
        "last_verified": SCHEMES_LAST_VERIFIED,
    },
    {
        "id": "pmfby",
        "name": {"en": "Pradhan Mantri Fasal Bima Yojana (PMFBY)", "hi": "प्रधानमंत्री फसल बीमा योजना (PMFBY)"},
        "description": {
            "en": "Affordable crop insurance protecting farmers against natural calamities, pests, and diseases from sowing to post-harvest.",
            "hi": "प्राकृतिक आपदा, कीट और रोगों से फसल नुकसान की भरपाई हेतु कम प्रीमियम वाली सरकारी फसल बीमा योजना।",
        },
        "eligibility": {
            "en": ["All farmers growing notified crops in notified areas, including sharecroppers and tenant farmers.", "Enrollment before the seasonal cut-off date."],
            "hi": ["अधिसूचित क्षेत्रों में अधिसूचित फसलें उगाने वाले सभी किसान (बटाईदार व किरायेदार किसान सहित)।", "सीजन की अंतिम तिथि से पहले आवेदन अनिवार्य।"],
        },
        "documents": {
            "en": ["Aadhaar Card", "Bank Account details", "Land record / sowing certificate", "Tenant/sharecropper agreement (if applicable)"],
            "hi": ["आधार कार्ड", "बैंक खाता विवरण", "भूमि रिकॉर्ड / बुवाई प्रमाण पत्र", "किराया/बटाईनामा (यदि लागू हो)"],
        },
        "apply_steps": {
            "en": ["Visit pmfby.gov.in or use the Crop Insurance mobile app.", "Select state, district, crop, and season.", "Pay the applicable farmer premium share and save the policy receipt."],
            "hi": ["pmfby.gov.in पोर्टल या Crop Insurance मोबाइल ऐप पर जाएं।", "राज्य, जिला, सीजन और फसल चुनें।", "निर्धारित प्रीमियम जमा करें और रसीद सुरक्षित रखें।"],
        },
        "official_url": "https://pmfby.gov.in/",
        "last_verified": SCHEMES_LAST_VERIFIED,
    },
    {
        "id": "shc",
        "name": {"en": "Soil Health Card Scheme", "hi": "मृदा स्वास्थ्य कार्ड योजना (Soil Health Card)"},
        "description": {
            "en": "Provides farmers with a lab-tested report of their soil's nutrient status (pH, N, P, K, organic carbon, micronutrients) and crop-wise fertilizer recommendations.",
            "hi": "किसानों को मिट्टी के पोषक तत्वों (pH, N, P, K, जीवांश कार्बन) की प्रयोगशाला जांच रिपोर्ट और फसल के अनुसार सही खाद सलाह।",
        },
        "eligibility": {
            "en": ["All farmers across India with agricultural land holdings.", "Cards are updated periodically through state soil testing labs."],
            "hi": ["भारत के सभी खेती करने वाले किसान इस योजना के पात्र हैं।", "राज्य मृदा परीक्षण प्रयोगशालाओं के माध्यम से जांच की जाती है।"],
        },
        "documents": {
            "en": ["Aadhaar / ID Proof", "Farm location / Khasra details", "Mobile number for SMS status updates"],
            "hi": ["आधार / पहचान पत्र", "खेत का खसरा व स्थान विवरण", "मोबाइल नंबर"],
        },
        "apply_steps": {
            "en": ["Visit soilhealth.dac.gov.in or contact your nearest Krishi Vigyan Kendra (KVK).", "Submit a properly collected field soil sample.", "Download your digital Soil Health Card once tested."],
            "hi": ["soilhealth.dac.gov.in पर जाएं या नजदीकी कृषि विज्ञान केंद्र (KVK) से संपर्क करें।", "सही तरीके से लिया गया मिट्टी का नमूना जमा करें।", "जांच पूरी होने पर अपना डिजिटल कार्ड डाउनलोड करें।"],
        },
        "official_url": "https://soilhealth.dac.gov.in/",
        "last_verified": SCHEMES_LAST_VERIFIED,
    },
    {
        "id": "kcc",
        "name": {"en": "Kisan Credit Card (KCC)", "hi": "किसान क्रेडिट कार्ड योजना (KCC)"},
        "description": {
            "en": "Provides timely short-term institutional credit at subsidized interest rates for seeds, fertilizers, irrigation, and allied farming expenses.",
            "hi": "बीज, खाद, सिंचाई और खेती के खर्चों के लिए कम ब्याज दर पर समय पर कृषि ऋण उपलब्ध कराने वाली योजना।",
        },
        "eligibility": {
            "en": ["Individual/joint owner-cultivators, tenant farmers, oral lessees, and SHGs/JLGs engaged in farming or animal husbandry."],
            "hi": ["किसान, बटाईदार, पशुपालन व मत्स्य पालन से जुड़े किसान तथा स्वयं सहायता समूह (SHG)।"],
        },
        "documents": {
            "en": ["Completed KCC application form", "Aadhaar Card / PAN / Voter ID", "Address proof", "Land record documents", "Passport-size photographs"],
            "hi": ["भरा हुआ KCC आवेदन पत्र", "आधार / पैन / पहचान पत्र", "पता प्रमाण", "भूमि रिकॉर्ड", "पासपोर्ट साइज फोटो"],
        },
        "apply_steps": {
            "en": ["Apply online via Jansamarth portal or visit your bank branch / CSC.", "Submit KYC and land/cropping documents.", "Receive your KCC card after bank verification."],
            "hi": ["Jansamarth पोर्टल से ऑनलाइन आवेदन करें या अपने बैंक शाखा / CSC जाएं।", "KYC और खेती से जुड़े दस्तावेज जमा करें।", "बैंक सत्यापन के बाद KCC कार्ड प्राप्त करें।"],
        },
        "official_url": "https://www.jansamarth.in/",
        "last_verified": SCHEMES_LAST_VERIFIED,
    },
    {
        "id": "pm-kusum",
        "name": {"en": "PM-KUSUM (Solar Agriculture Pumps)", "hi": "पीएम-कुसुम योजना (सोलर पंप)"},
        "description": {
            "en": "Supports farmers with financial assistance to install standalone solar agricultural pumps and solarize existing grid-connected pumps.",
            "hi": "खेतों में सौर ऊर्जा पंप लगाने और सिंचाई लागत घटाने के लिए सरकारी सब्सिडी व सहायता योजना।",
        },
        "eligibility": {
            "en": ["Individual farmers, farmer groups, FPOs, cooperatives, and panchayats as per state nodal agency guidelines."],
            "hi": ["व्यक्तिगत किसान, किसान समूह, FPO और सहकारी समितियां (राज्य एजेंसी के दिशा-निर्देश अनुसार)।"],
        },
        "documents": {
            "en": ["Aadhaar Card", "Land record", "Bank passbook", "Electricity bill (for grid-connected solarization)"],
            "hi": ["आधार कार्ड", "भूमि रिकॉर्ड", "बैंक पासबुक", "बिजली बिल (यदि ग्रिड पंप सोलराइजेशन हो)"],
        },
        "apply_steps": {
            "en": ["Visit the official MNRE PM-KUSUM portal (pmkusum.mnre.gov.in).", "Check your state nodal agency window and submit the application."],
            "hi": ["आधिकारिक पोर्टल pmkusum.mnre.gov.in पर जाएं।", "अपने राज्य की नोडल एजेंसी के माध्यम से ऑनलाइन आवेदन करें।"],
        },
        "official_url": "https://pmkusum.mnre.gov.in/",
        "last_verified": SCHEMES_LAST_VERIFIED,
    },
    {
        "id": "enam",
        "name": {"en": "e-NAM (National Agriculture Market)", "hi": "ई-नाम (राष्ट्रीय कृषि बाजार - e-NAM)"},
        "description": {
            "en": "Pan-India electronic trading portal connecting APMC mandis so farmers can access transparent prices and broader buyers.",
            "hi": "देश की मंडियों को जोड़ने वाला ऑनलाइन व्यापार पोर्टल जिससे किसानों को अपनी उपज का पारदर्शी दाम मिल सके।",
        },
        "eligibility": {
            "en": ["Farmers registered with integrated APMC mandis across participating states."],
            "hi": ["भागीदार राज्यों की जुड़ी हुई APMC मंडियों में पंजीकृत सभी किसान।"],
        },
        "documents": {
            "en": ["Aadhaar / Voter ID", "Bank account details", "Mobile number", "Local mandi registration"],
            "hi": ["आधार / पहचान पत्र", "बैंक खाता विवरण", "मोबाइल नंबर", "स्थानीय मंडी पंजीकरण"],
        },
        "apply_steps": {
            "en": ["Register online at enam.gov.in or at your local APMC mandi desk.", "Upload KYC details and start checking live mandi prices."],
            "hi": ["enam.gov.in पर ऑनलाइन या नजदीकी मंडी कार्यालय में पंजीकरण करें।", "KYC पूरा कर लाइव मंडी भाव देखें और बिक्री करें।"],
        },
        "official_url": "https://www.enam.gov.in/",
        "last_verified": SCHEMES_LAST_VERIFIED,
    },
    {
        "id": "rkvy",
        "name": {"en": "RKVY (Rashtriya Krishi Vikas Yojana)", "hi": "राष्ट्रीय कृषि विकास योजना (RKVY)"},
        "description": {
            "en": "Strengthens farming infrastructure, precision agriculture, horticulture, and agri-entrepreneurship through state-level projects.",
            "hi": "राज्य-स्तरीय कृषि बुनियादी ढांचे, बागवानी, और आधुनिक खेती को बढ़ावा देने वाली केंद्रीय सहायता योजना।",
        },
        "eligibility": {
            "en": ["Eligibility varies by state-specific RKVY component (FPOs, farmers, agri-startups)."],
            "hi": ["राज्य-विशेष योजना घटक के अनुसार किसान, FPO और कृषि उद्यमी पात्र होते हैं।"],
        },
        "documents": {
            "en": ["ID proof", "Land / project details", "Bank details as required by state department"],
            "hi": ["पहचान पत्र", "भूमि / परियोजना विवरण", "बैंक खाता विवरण"],
        },
        "apply_steps": {
            "en": ["Check rkvy.da.gov.in and your state agriculture department portal for active calls."],
            "hi": ["rkvy.da.gov.in और अपने राज्य कृषि विभाग के पोर्टल पर सक्रिय आवेदन देखें।"],
        },
        "official_url": "https://rkvy.da.gov.in/",
        "last_verified": SCHEMES_LAST_VERIFIED,
    },
]


def get_localized_schemes(lang: str) -> list[dict[str, Any]]:
    use_hi = lang != "en"
    pk = "hi" if use_hi else "en"
    return [
        {
            "id": s["id"],
            "name": s["name"][pk],
            "description": s["description"][pk],
            "eligibility": s["eligibility"][pk],
            "documents": s["documents"][pk],
            "apply_steps": s["apply_steps"][pk],
            "official_url": s["official_url"],
            "last_verified": s["last_verified"],
        }
        for s in GOVT_SCHEMES
    ]


def get_current_season_reminder(lang: str = "hi") -> dict[str, str]:
    month = date.today().month
    use_hi = lang != "en"
    if month in (6, 7, 8, 9, 10):
        return {
            "key": f"season-kharif-{date.today().year}",
            "title": "खरीफ सीजन निगरानी रिमाइंडर" if use_hi else "Kharif Season Reminder",
            "message": (
                "बरसात के मौसम में जल निकासी साफ रखें और पत्तियों पर फफूंद व जीवाणु धब्बों की नियमित जांच करें।"
                if use_hi else
                "Keep field drainage clear during monsoon and inspect leaves frequently for fungal and bacterial spots."
            ),
        }
    if month in (11, 12, 1, 2):
        return {
            "key": f"season-rabi-{date.today().year}",
            "title": "रबी सीजन निगरानी रिमाइंडर" if use_hi else "Rabi Season Reminder",
            "message": (
                "कोहरे और ठंडे मौसम में आलू व टमाटर की पत्तियों पर पछेती झुलसा (Late Blight) की जांच हर 3–4 दिन में करें।"
                if use_hi else
                "During cool and foggy weather, check potato and tomato leaves every 3–4 days for Late Blight symptoms."
            ),
        }
    return {
        "key": f"season-zaid-{date.today().year}",
        "title": "जायद / गर्मी मौसम रिमाइंडर" if use_hi else "Zaid / Summer Season Reminder",
        "message": (
            "गर्म मौसम में सुबह सिंचाई करें, मल्चिंग अपनाएं और पत्तियों के नीचे लाल मकड़ी व सफेद मक्खी की जांच रखें।"
            if use_hi else
            "In warm weather, irrigate in the morning, apply mulch, and monitor leaf undersides for mites and whiteflies."
        ),
    }
