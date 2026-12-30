"""Nearby Seed & Fertilizer Stores (नज़दीकी बीज-खाद भंडार) via OpenStreetMap Overpass API.

100% genuine live open-map data + exact Haversine distance + Google Maps fallback links.
Never fabricates fake shops or fake phone numbers.
"""

import logging
import math
import re
from typing import Optional
from urllib.parse import quote_plus

import requests
from fastapi import APIRouter, HTTPException, Query

from .phase3_services import _resolve_location_cached

logger = logging.getLogger("krishi_doctor.stores")
router = APIRouter()

OVERPASS_ENDPOINTS = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
]
_HEADERS = {"User-Agent": "KrishiDoctor/3.0 (AgriTech Assistant)"}


def _haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return round(2 * r * math.asin(math.sqrt(a)), 2)


def _format_address(tags: dict) -> Optional[str]:
    parts = [
        tags.get("addr:housenumber"),
        tags.get("addr:street"),
        tags.get("addr:suburb") or tags.get("addr:locality"),
        tags.get("addr:city") or tags.get("addr:district") or tags.get("addr:town"),
        tags.get("addr:state"),
        tags.get("addr:postcode"),
    ]
    clean = [str(p).strip() for p in parts if p and str(p).strip()]
    return ", ".join(clean) if clean else None


_AGRI_SHOP_TAGS = {"agrarian", "seeds", "fertilizer", "fertiliser", "garden_centre", "farm", "pesticides"}
_EXCLUDE_NAME_RE = re.compile(
    r"\b(gym|akhada|khadra|khadi|hospital|health\s*cent|clinic|medical|pharmacy|school|college|university|"
    r"bank|atm|hotel|restaurant|cafe|dhaba|mandir|temple|masjid|mosque|church|gurudwara|mall|cinema|"
    r"salon|boutique|garment|jewel|colony|enclave|apartments?|flats?|park|chowk|station|crossing|"
    r"office|nideshalaya|directorate|ministry|police|court|petrol|pump|godown)\b",
    re.IGNORECASE,
)
_EXCLUDE_NON_SHOP_KEYS = ("healthcare", "leisure", "place", "highway", "railway", "natural", "waterway", "sport")
_AGRI_NAME_WORD_RE = re.compile(
    r"(\b(beej|bij|khad|fertiliz\w*|fertilis\w*|iffco|kribhco|pesticid\w*|keetnashak|krishi\s*(seva|kendra|bhandar|store|center|centre|vikas|agro|udyog)|agro\s*(cent|care|seed|chem|agency|clinic|store|bhandar|kendra|input|traders|enterprise)|seeds?|urea|nursery)\b|बीज|खाद|कृषि\s*(सेवा|केंद्र|भंडार)|कीटनाशक)",
    re.IGNORECASE,
)


def _is_valid_agri_store(tags: dict) -> bool:
    name = (tags.get("name") or "").strip()
    if not name:
        return False
    shop = (tags.get("shop") or "").lower()
    if _EXCLUDE_NAME_RE.search(name):
        return False
    # If explicitly tagged as a relevant agri shop, allow it.
    if shop in {"agrarian", "seeds", "fertilizer", "fertiliser", "pesticides", "garden_centre"}:
        return True
    # Reject places/gyms/clinics/roads/etc. matched only by name regex.
    if any(tags.get(k) for k in _EXCLUDE_NON_SHOP_KEYS):
        return False
    if shop == "farm" and _AGRI_NAME_WORD_RE.search(name):
        return True
    if tags.get("amenity") and tags.get("amenity") not in {"marketplace"}:
        return False
    if shop and shop not in _AGRI_SHOP_TAGS:
        # Avoid clothing/electronics/etc. shops that happen to have "agro" or "seed" in name unless clearly agri-input
        return bool(re.search(r"\b(beej|bij|khad|fertiliz|iffco|kribhco|pesticid|krishi\s*(seva|kendra|bhandar))\b", name, re.I))
    return bool(_AGRI_NAME_WORD_RE.search(name))


def _store_category(tags: dict) -> str:
    shop = (tags.get("shop") or "").lower()
    name = (tags.get("name") or "").lower()
    if any(k in name for k in ("iffco", "kribhco", "fertiliz", "fertilis", "urea", "खाद")) or re.search(r"\bkhad\b", name):
        return "Fertilizer / खाद"
    if any(k in name for k in ("beej", "seed", "nursery", "बीज")) or re.search(r"\bbij\b", name):
        return "Seeds / बीज"
    if any(k in name for k in ("pesticid", "keet", "insect", "कीटनाशक")):
        return "Crop Protection / कीटनाशक"
    if shop in {"agrarian", "farm", "seeds", "fertilizer", "fertiliser", "pesticides"}:
        return "Seed & Fertilizer / बीज-खाद"
    if shop == "garden_centre":
        return "Nursery & Seeds / नर्सरी-बीज"
    return "Agri Store / कृषि भंडार"


@router.get("/api/nearby-stores")
def find_nearby_stores(
    location: Optional[str] = Query(None),
    lat: Optional[float] = Query(None, ge=-90, le=90),
    lon: Optional[float] = Query(None, ge=-180, le=180),
    radius_km: int = Query(15, ge=2, le=40),
):
    resolved_label = ""
    if lat is None or lon is None:
        query = (location or "").strip()
        if not query:
            raise HTTPException(status_code=400, detail="Please enter your village/city/district or share GPS location.")
        try:
            loc = _resolve_location_cached(query)
        except LookupError:
            raise HTTPException(status_code=404, detail="Location not found. Try a nearby district or city name.")
        except Exception:
            raise HTTPException(status_code=503, detail="Location lookup is temporarily busy. Please try again.")
        lat = float(loc["latitude"])
        lon = float(loc["longitude"])
        resolved_label = ", ".join(p for p in [loc.get("name"), loc.get("state") or loc.get("admin1")] if p)
    else:
        resolved_label = f"{round(lat, 3)}, {round(lon, 3)}"

    radius_m = int(radius_km) * 1000
    name_radius_m = min(radius_m, 15000)

    overpass_query = (
        f"[out:json][timeout:14];"
        f"("
        f'node["shop"~"agrarian|seeds|fertilizer|fertiliser|pesticides|garden_centre|farm"](around:{radius_m},{lat},{lon});'
        f'way["shop"~"agrarian|seeds|fertilizer|fertiliser|pesticides|garden_centre|farm"](around:{radius_m},{lat},{lon});'
        f'node["name"~"beej|bij|khad|krishi|fertiliz|fertilis|seed|iffco|kribhco|pesticid|agro|nursery|बीज|खाद",i](around:{name_radius_m},{lat},{lon});'
        f'way["name"~"beej|bij|khad|krishi|fertiliz|fertilis|seed|iffco|kribhco|pesticid|agro|nursery|बीज|खाद",i](around:{name_radius_m},{lat},{lon});'
        f");"
        f"out center 80;"
    )

    elements = []
    source_unavailable = False
    for ep in OVERPASS_ENDPOINTS:
        try:
            resp = requests.post(ep, data={"data": overpass_query}, timeout=16, headers=_HEADERS)
            if resp.status_code == 200:
                elements = resp.json().get("elements") or []
                source_unavailable = False
                break
            source_unavailable = True
        except Exception as exc:
            logger.warning("Overpass endpoint failed (%s): %s", ep, exc)
            source_unavailable = True

    seen = set()
    stores = []
    for el in elements:
        tags = el.get("tags") or {}
        if not _is_valid_agri_store(tags):
            continue
        name = (tags.get("name") or "").strip()
        slat = el.get("lat") if el.get("lat") is not None else (el.get("center") or {}).get("lat")
        slon = el.get("lon") if el.get("lon") is not None else (el.get("center") or {}).get("lon")
        if slat is None or slon is None:
            continue
        key = (name.lower(), round(float(slat), 3), round(float(slon), 3))
        if key in seen:
            continue
        seen.add(key)

        phone = (tags.get("phone") or tags.get("contact:phone") or "").strip() or None
        dist_km = _haversine_km(lat, lon, float(slat), float(slon))
        stores.append({
            "id": f"{el.get('type', 'n')}-{el.get('id')}",
            "name": name,
            "category": _store_category(tags),
            "address": _format_address(tags),
            "phone": phone,
            "opening_hours": (tags.get("opening_hours") or "").strip() or None,
            "distance_km": dist_km,
            "lat": float(slat),
            "lon": float(slon),
            "maps_url": f"https://www.google.com/maps/dir/?api=1&destination={slat},{slon}",
        })

    stores.sort(key=lambda s: s["distance_km"])
    gmap_search_q = quote_plus(f"beej khad fertilizer seed shop near {resolved_label}")
    gmap_iffco_q = quote_plus(f"IFFCO Kisan Seva Kendra near {resolved_label}")

    return {
        "location": resolved_label,
        "lat": lat,
        "lon": lon,
        "radius_km": radius_km,
        "count": len(stores),
        "source": "OpenStreetMap (live)",
        "source_unavailable": source_unavailable,
        "google_maps_search_url": f"https://www.google.com/maps/search/?api=1&query={gmap_search_q}",
        "iffco_search_url": f"https://www.google.com/maps/search/?api=1&query={gmap_iffco_q}",
        "stores": stores[:30],
    }
