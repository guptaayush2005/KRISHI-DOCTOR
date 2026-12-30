"""Pan-India Smart Spray Timing & Regional Outbreak Alert Radar APIs (Every State & District).

STRICT HONESTY POLICY:
- Smart Spray Timing derives EVERY verdict from live weather data (Open-Meteo + wttr.in fallback).
- Outbreak Alert Radar aggregates ONLY real anonymized scans stored in the database (`scans` table).
  Zero fabricated outbreaks, zero fake farmer counts, zero personal PII exposed.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from typing import Any, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from .config import normalize_lang
from .database import get_db
from .models import Scan
from .phase3_services import fetch_5day_forecast

router = APIRouter()

INDIAN_STATES_AND_UTS = [
    "Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar", "Chhattisgarh",
    "Goa", "Gujarat", "Haryana", "Himachal Pradesh", "Jharkhand",
    "Karnataka", "Kerala", "Madhya Pradesh", "Maharashtra", "Manipur",
    "Meghalaya", "Mizoram", "Nagaland", "Odisha", "Punjab",
    "Rajasthan", "Sikkim", "Tamil Nadu", "Telangana", "Tripura",
    "Uttar Pradesh", "Uttarakhand", "West Bengal",
    "Andaman and Nicobar Islands", "Chandigarh", "Dadra and Nagar Haveli and Daman and Diu",
    "Delhi", "Jammu and Kashmir", "Ladakh", "Lakshadweep", "Puducherry",
]


def _classify_spray_day(day: dict[str, Any], use_hi: bool) -> dict[str, Any]:
    rain_prob = float(day.get("rain_probability") or 0.0)
    rain_mm = float(day.get("rain_mm") or 0.0)
    wind = float(day.get("wind_max_kmh") or 0.0)
    tmax = day.get("temp_max")
    tmax_val = float(tmax) if tmax is not None else 28.0

    if rain_prob >= 50 or rain_mm >= 2.0:
        return {
            "status": "avoid_rain",
            "badge": "रोकें — बारिश" if use_hi else "AVOID — Rain Risk",
            "best_window": "छिड़काव न करें (बारिश से दवा धुल जाएगी)" if use_hi else "Skip spraying today (rain wash-off risk)",
            "reason": (
                f"बारिश की संभावना {int(rain_prob)}% ({rain_mm:.1f} mm) — दवा का असर कम हो सकता है।"
                if use_hi
                else f"Rain probability {int(rain_prob)}% ({rain_mm:.1f} mm) — high wash-off risk."
            ),
        }
    if wind >= 18.0:
        return {
            "status": "avoid_wind",
            "badge": "रोकें — तेज़ हवा" if use_hi else "AVOID — High Wind",
            "best_window": "हवा शांत होने पर ही छिड़काव करें" if use_hi else "Wait for calmer wind (<15 km/h)",
            "reason": (
                f"अधिकतम हवा {wind:.1f} km/h — दवा उड़कर पड़ोसी फसल/शरीर पर जा सकती है।"
                if use_hi
                else f"Peak wind {wind:.1f} km/h — spray drift & safety risk."
            ),
        }
    if tmax_val >= 36.0:
        return {
            "status": "timing_careful",
            "badge": "सुबह/शाम केवल" if use_hi else "Morning / Evening Only",
            "best_window": "सुबह 6–8 बजे या शाम 5–7 बजे" if use_hi else "6–8 AM or 5–7 PM only",
            "reason": (
                f"तेज़ गर्मी ({tmax_val:.0f}°C) — दोपहर के छिड़काव से पत्ती झुलस सकती है।"
                if use_hi
                else f"High heat ({tmax_val:.0f}°C) — avoid midday evaporation/leaf scorch."
            ),
        }
    return {
        "status": "good",
        "badge": "छिड़काव के लिए अनुकूल" if use_hi else "GOOD SPRAY WINDOW",
        "best_window": "सुबह 6–10 बजे (सबसे बेहतर)" if use_hi else "6–10 AM (ideal calm window)",
        "reason": (
            f"मौसम शुष्क व शांत है (बारिश {int(rain_prob)}%, हवा {wind:.1f} km/h)।"
            if use_hi
            else f"Dry and calm conditions (rain {int(rain_prob)}%, wind {wind:.1f} km/h)."
        ),
    }


@router.get("/api/meta/states")
def list_indian_states():
    return {"count": len(INDIAN_STATES_AND_UTS), "states": INDIAN_STATES_AND_UTS}


@router.get("/api/spray-timing")
def get_spray_timing(
    location: Optional[str] = Query(None, max_length=160),
    state: Optional[str] = Query(None, max_length=80),
    lat: Optional[float] = Query(None, ge=-90, le=90),
    lon: Optional[float] = Query(None, ge=-180, le=180),
    lang: str = Query("hi"),
):
    use_lang = normalize_lang(lang)
    use_hi = use_lang in {"hi", "bho"}

    query_loc = None
    if location and location.strip():
        query_loc = location.strip()
        if state and state.strip() and state.strip().lower() not in query_loc.lower():
            query_loc = f"{query_loc}, {state.strip()}"
    elif state and state.strip():
        query_loc = state.strip()

    if not query_loc and (lat is None or lon is None):
        raise HTTPException(
            status_code=400,
            detail="Please provide a district/city name, state, or GPS coordinates.",
        )

    try:
        weather = fetch_5day_forecast(location=query_loc, lat=lat, lon=lon, lang=use_lang)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Live weather unavailable: {type(exc).__name__}")

    days_out = []
    best_next_window = None
    for d in weather.get("forecast") or []:
        rec = _classify_spray_day(d, use_hi)
        row = {
            "date": d.get("date"),
            "description": d.get("description"),
            "temp_max": d.get("temp_max"),
            "temp_min": d.get("temp_min"),
            "rain_probability": d.get("rain_probability"),
            "rain_mm": d.get("rain_mm"),
            "wind_max_kmh": d.get("wind_max_kmh"),
            **rec,
        }
        days_out.append(row)
        if best_next_window is None and rec["status"] in {"good", "timing_careful"}:
            best_next_window = row

    today = days_out[0] if days_out else None
    return {
        "location": weather.get("location") or {"name": query_loc},
        "source": weather.get("source"),
        "current": weather.get("current"),
        "today": today,
        "best_next_window": best_next_window,
        "days": days_out,
        "disclaimer": (
            "यह मौसम-आधारित छिड़काव समय सुझाव है। दवा और मात्रा के लिए हमेशा पैकेट लेबल और स्थानीय KVK से पुष्टि करें।"
            if use_hi
            else "Weather-based spray timing guidance only. Always verify product choice and dosage via approved labels and local KVK."
        ),
    }


@router.get("/api/outbreak-radar")
def get_outbreak_radar(
    district: Optional[str] = Query(None, max_length=120),
    state: Optional[str] = Query(None, max_length=80),
    days: int = Query(14, ge=1, le=90),
    lang: str = Query("hi"),
    db: Session = Depends(get_db),
):
    use_lang = normalize_lang(lang)
    use_hi = use_lang in {"hi", "bho"}
    cutoff = datetime.now(timezone.utc) - timedelta(days=days)

    q = (
        db.query(
            Scan.location_name,
            Scan.crop_name,
            Scan.crop_key,
            Scan.disease_name,
            Scan.prediction_key,
            Scan.created_at,
        )
        .filter(
            Scan.status == "diseased",
            Scan.created_at >= cutoff,
            Scan.location_name.isnot(None),
        )
        .all()
    )

    dist_q = (district or "").strip().lower()
    state_q = (state or "").strip().lower()

    regional_counts: Counter = Counter()
    regional_meta: dict[tuple[str, str], dict[str, Any]] = {}
    all_hotspots_counts: Counter = Counter()
    all_hotspots_meta: dict[tuple[str, str, str], dict[str, Any]] = {}
    total_geo_scans = 0
    unique_districts: set[str] = set()

    for loc_name, crop_name, crop_key, disease_name, pred_key, created_at in q:
        loc_clean = (loc_name or "").strip()
        if not loc_clean:
            continue
        total_geo_scans += 1
        loc_low = loc_clean.lower()
        unique_districts.add(loc_clean)

        hkey = (loc_clean, crop_key or crop_name or "crop", pred_key or disease_name or "disease")
        all_hotspots_counts[hkey] += 1
        if hkey not in all_hotspots_meta:
            all_hotspots_meta[hkey] = {
                "location": loc_clean,
                "crop_name": crop_name or crop_key or "Crop",
                "disease_name": disease_name or pred_key or "Disease",
                "last_seen": created_at.isoformat() if created_at else None,
            }

        match_dist = (not dist_q) or (dist_q in loc_low)
        match_state = (not state_q) or (state_q in loc_low)
        if (dist_q or state_q) and match_dist and match_state:
            rkey = (crop_key or crop_name or "crop", pred_key or disease_name or "disease")
            regional_counts[rkey] += 1
            if rkey not in regional_meta:
                regional_meta[rkey] = {
                    "crop_name": crop_name or crop_key or "Crop",
                    "disease_name": disease_name or pred_key or "Disease",
                    "last_seen": created_at.isoformat() if created_at else None,
                }

    regional_alerts = []
    for rkey, cnt in regional_counts.most_common(12):
        lvl = "high" if cnt >= 5 else ("watch" if cnt >= 2 else "low")
        regional_alerts.append({
            **regional_meta[rkey],
            "cases": cnt,
            "alert_level": lvl,
            "advice": (
                "आसपास कई मामले दिखे — तुरंत खेत की जांच करें और मौसम देखकर बचाव स्प्रे तय करें।"
                if (use_hi and lvl in {"high", "watch"})
                else (
                    "Multiple recent detections nearby — inspect your field promptly and check Spray Timing."
                    if lvl in {"high", "watch"}
                    else ("शुरुआती रिपोर्ट — नियमित निगरानी रखें।" if use_hi else "Early single detection — keep scouting.")
                )
            ),
        })

    pan_india_hotspots = []
    for hkey, cnt in all_hotspots_counts.most_common(15):
        lvl = "high" if cnt >= 5 else ("watch" if cnt >= 2 else "low")
        pan_india_hotspots.append({
            **all_hotspots_meta[hkey],
            "cases": cnt,
            "alert_level": lvl,
        })

    regional_total = sum(regional_counts.values())
    overall_level = (
        "high" if any(a["alert_level"] == "high" for a in regional_alerts)
        else ("watch" if any(a["alert_level"] == "watch" for a in regional_alerts)
              else ("low" if regional_total > 0 else "none"))
    )

    return {
        "scope": "pan_india",
        "window_days": days,
        "filter": {"state": state or None, "district": district or None},
        "summary": {
            "regional_cases": regional_total,
            "overall_level": overall_level,
            "pan_india_geo_diseased_scans": total_geo_scans,
            "active_districts_count": len(unique_districts),
        },
        "regional_alerts": regional_alerts,
        "pan_india_hotspots": pan_india_hotspots,
        "states": INDIAN_STATES_AND_UTS,
        "honesty_note": (
            "यह केवल असली और अनाम (anonymous) किसान स्कैन डेटा पर आधारित है — कोई नकली या अनुमानित अलर्ट नहीं दिखाया जाता।"
            if use_hi
            else "Aggregated strictly from real anonymized scans with location enabled — zero synthetic or fabricated alerts."
        ),
    }
