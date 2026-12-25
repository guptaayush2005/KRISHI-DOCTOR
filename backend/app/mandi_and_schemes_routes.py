"""Live APMC Mandi Rates (data.gov.in Agmarknet) + Auto-Updated Govt Schemes Feed (PIB / News RSS)."""

import logging
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from typing import Optional

import requests
from fastapi import APIRouter, Depends, Query
from sqlalchemy import desc
from sqlalchemy.orm import Session

from .config import DATA_GOV_API_KEY, MANDI_RESOURCE_ID
from .database import get_db
from .models import GovtSchemeUpdate, MandiPriceCache

logger = logging.getLogger("krishi_doctor.mandi")
router = APIRouter()

# Official public sample key published by data.gov.in docs (used only if user omits DATA_GOV_API_KEY).
# Set DATA_GOV_API_KEY in backend env for dedicated higher production quota.
_PUBLIC_DATAGOV_SAMPLE_KEY = "579b464db66ec23bdd000001cdd3946e44ce4aad7209ff7b23ac571b"
_CACHE_TTL_HOURS = 6
_HEADERS = {"User-Agent": "KrishiDoctor/3.0"}

POPULAR_STATES = [
    "Uttar Pradesh", "Maharashtra", "Madhya Pradesh", "Bihar", "Rajasthan",
    "Punjab", "Haryana", "Gujarat", "West Bengal", "Karnataka",
    "Andhra Pradesh", "Telangana", "Tamil Nadu", "Odisha", "Kerala",
    "Jharkhand", "Chhattisgarh", "Assam", "Uttarakhand", "Himachal Pradesh",
]

POPULAR_COMMODITIES = [
    {"en": "Tomato", "hi": "टमाटर"},
    {"en": "Potato", "hi": "आलू"},
    {"en": "Onion", "hi": "प्याज"},
    {"en": "Wheat", "hi": "गेहूं"},
    {"en": "Paddy(Dhan)(Common)", "hi": "धान"},
    {"en": "Rice", "hi": "चावल"},
    {"en": "Mustard", "hi": "सरसों"},
    {"en": "Soyabean", "hi": "सोयाबीन"},
    {"en": "Maize", "hi": "मक्का"},
    {"en": "Cotton", "hi": "कपास"},
    {"en": "Cauliflower", "hi": "फूलगोभी"},
    {"en": "Brinjal", "hi": "बैंगन"},
    {"en": "Green Chilli", "hi": "हरी मिर्च"},
    {"en": "Banana", "hi": "केला"},
    {"en": "Apple", "hi": "सेब"},
]

_SCHEME_FEEDS = [
    (
        "en",
        "official_pib",
        "Official PIB (pib.gov.in)",
        "https://news.google.com/rss/search?q=site:pib.gov.in+(farmer+OR+agriculture+OR+PM-KISAN+OR+PMFBY+OR+MSP+OR+Kisan)+when:30d&hl=en-IN&gl=IN&ceid=IN:en",
    ),
    (
        "hi",
        "scheme_news",
        "Farmer Scheme News (Hindi)",
        "https://news.google.com/rss/search?q=(PM-KISAN+OR+PMFBY+OR+किसान+योजना+OR+MSP+OR+कृषि+योजना)+when:30d&hl=hi&gl=IN&ceid=IN:hi",
    ),
]


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def _to_float(val) -> Optional[float]:
    try:
        return float(val) if val not in (None, "", "NA") else None
    except (TypeError, ValueError):
        return None


def _sync_mandi_from_api(state: str, district: str, commodity: str, limit: int) -> list[dict]:
    api_key = DATA_GOV_API_KEY or _PUBLIC_DATAGOV_SAMPLE_KEY
    params = {
        "api-key": api_key,
        "format": "json",
        "limit": max(10, min(100, int(limit))),
    }
    if state:
        params["filters[state.keyword]"] = state
    if district:
        params["filters[district]"] = district
    if commodity:
        params["filters[commodity]"] = commodity

    url = f"https://api.data.gov.in/resource/{MANDI_RESOURCE_ID}"
    resp = requests.get(url, params=params, timeout=12, headers=_HEADERS)
    if resp.status_code != 200:
        raise RuntimeError(f"data.gov.in returned HTTP {resp.status_code}")
    payload = resp.json()
    records = payload.get("records") or []
    return records


def _serialize_mandi(row: MandiPriceCache) -> dict:
    return {
        "id": row.id,
        "state": row.state,
        "district": row.district,
        "market": row.market,
        "commodity": row.commodity,
        "variety": row.variety,
        "grade": row.grade,
        "arrival_date": row.arrival_date,
        "min_price": row.min_price,
        "max_price": row.max_price,
        "modal_price": row.modal_price,
        "unit": "₹ / Quintal",
        "fetched_at": row.fetched_at.isoformat() if row.fetched_at else None,
    }


@router.get("/api/mandi/filters")
def get_mandi_filters():
    return {
        "states": POPULAR_STATES,
        "commodities": POPULAR_COMMODITIES,
        "source": "Agmarknet / data.gov.in (Govt. of India)",
        "using_dedicated_key": bool(DATA_GOV_API_KEY),
    }


@router.get("/api/mandi/rates")
def get_live_mandi_rates(
    state: Optional[str] = Query(None),
    district: Optional[str] = Query(None),
    commodity: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    limit: int = Query(50, ge=5, le=100),
    refresh: bool = Query(False),
    db: Session = Depends(get_db),
):
    clean_state = (state or "").strip()
    clean_district = (district or "").strip()
    clean_commodity = (commodity or "").strip()
    clean_search = (search or "").strip().lower()

    # Check fresh cache matching the requested filters
    q = db.query(MandiPriceCache)
    if clean_state:
        q = q.filter(MandiPriceCache.state.ilike(clean_state))
    if clean_district:
        q = q.filter(MandiPriceCache.district.ilike(f"%{clean_district}%"))
    if clean_commodity:
        q = q.filter(MandiPriceCache.commodity.ilike(f"%{clean_commodity}%"))

    cutoff = _utcnow() - timedelta(hours=_CACHE_TTL_HOURS)
    cached_rows = q.order_by(desc(MandiPriceCache.fetched_at)).limit(limit).all()
    latest_ts = cached_rows[0].fetched_at if cached_rows else None
    if latest_ts and latest_ts.tzinfo is None:
        latest_ts = latest_ts.replace(tzinfo=timezone.utc)
    is_fresh = bool(cached_rows) and latest_ts is not None and latest_ts >= cutoff

    live_fetched = False
    is_stale = False
    error_note = None

    if refresh or not is_fresh:
        try:
            records = _sync_mandi_from_api(clean_state, clean_district, clean_commodity, limit=limit)
            if records:
                # Replace stale matching slice cleanly before storing fresh records
                del_q = db.query(MandiPriceCache)
                if clean_state:
                    del_q = del_q.filter(MandiPriceCache.state.ilike(clean_state))
                if clean_district:
                    del_q = del_q.filter(MandiPriceCache.district.ilike(f"%{clean_district}%"))
                if clean_commodity:
                    del_q = del_q.filter(MandiPriceCache.commodity.ilike(f"%{clean_commodity}%"))
                if not (clean_state or clean_district or clean_commodity):
                    del_q.delete(synchronize_session=False)
                else:
                    del_q.delete(synchronize_session=False)

                now = _utcnow()
                for rec in records:
                    db.add(MandiPriceCache(
                        state=(rec.get("state") or "India").strip()[:80],
                        district=(rec.get("district") or "").strip()[:120] or None,
                        market=(rec.get("market") or "APMC Mandi").strip()[:160],
                        commodity=(rec.get("commodity") or "").strip()[:120],
                        variety=(rec.get("variety") or "").strip()[:120] or None,
                        grade=(rec.get("grade") or "").strip()[:80] or None,
                        arrival_date=(rec.get("arrival_date") or "").strip()[:32] or None,
                        min_price=_to_float(rec.get("min_price")),
                        max_price=_to_float(rec.get("max_price")),
                        modal_price=_to_float(rec.get("modal_price")),
                        fetched_at=now,
                    ))
                db.commit()
                live_fetched = True
                cached_rows = q.order_by(desc(MandiPriceCache.fetched_at)).limit(limit).all()
                latest_ts = now
        except Exception as exc:
            logger.warning("Mandi live fetch failed: %s", exc)
            is_stale = bool(cached_rows)
            error_note = "Live mandi server busy right now — showing last cached rates." if cached_rows else "Live mandi server is temporarily unreachable. Use official Agmarknet/e-NAM links below."

    items = [_serialize_mandi(r) for r in cached_rows]
    if clean_search:
        items = [
            it for it in items
            if clean_search in (it["market"] or "").lower()
            or clean_search in (it["district"] or "").lower()
            or clean_search in (it["commodity"] or "").lower()
            or clean_search in (it["state"] or "").lower()
        ]

    return {
        "count": len(items),
        "live_fetched": live_fetched,
        "is_stale": is_stale,
        "last_synced_at": latest_ts.isoformat() if latest_ts else None,
        "source": "Govt. of India Agmarknet / data.gov.in",
        "using_dedicated_key": bool(DATA_GOV_API_KEY),
        "notice": error_note,
        "official_links": [
            {"label": "Agmarknet Portal", "url": "https://agmarknet.gov.in/"},
            {"label": "e-NAM Trade Data", "url": "https://www.enam.gov.in/web/dashboard/trade-data"},
        ],
        "rates": items,
    }


_AGRI_KEYWORDS = (
    "farmer", "kisan", "krishi", "agri", "crop", "fasal", "bima", "pm-kisan",
    "pmfby", "msp", "fertiliz", "soil", "irrigat", "mandi", "seed", "pranam",
    "horticult", "wheat", "paddy", "rice", "cotton", "pulses", "oilseed",
    "किसान", "कृषि", "फसल", "बीमा", "खाद", "उर्वरक", "सिंचाई", "मंडी", "बीज", "धान", "गेहूं",
)


def _is_agri_relevant(title: str) -> bool:
    low = (title or "").lower()
    return any(kw in low for kw in _AGRI_KEYWORDS)


def _sync_scheme_feeds(db: Session, max_per_feed: int = 12) -> int:
    added = 0
    now = _utcnow()
    for lang, category, default_source, feed_url in _SCHEME_FEEDS:
        try:
            resp = requests.get(feed_url, timeout=12, headers=_HEADERS)
            if resp.status_code != 200 or b"<item>" not in resp.content:
                continue
            root = ET.fromstring(resp.content)
            items = root.findall(".//item")[:35]
            kept = 0
            for it in items:
                if kept >= max_per_feed:
                    break
                title = (it.findtext("title") or "").strip()[:340]
                if not _is_agri_relevant(title):
                    continue
                link = (it.findtext("link") or "").strip()[:590]
                pub_raw = (it.findtext("pubDate") or "").strip()[:75]
                src_el = it.find("source")
                source_name = (src_el.text.strip() if src_el is not None and src_el.text else default_source)[:135]
                if not title or not link:
                    continue
                if db.query(GovtSchemeUpdate).filter(GovtSchemeUpdate.source_url == link).first():
                    continue
                pub_ts = None
                if pub_raw:
                    try:
                        pub_ts = parsedate_to_datetime(pub_raw)
                    except Exception:
                        pub_ts = now
                db.add(GovtSchemeUpdate(
                    title=title,
                    source_name=source_name,
                    source_url=link,
                    language=lang,
                    category=category,
                    published_at=pub_raw or None,
                    published_ts=pub_ts or now,
                    fetched_at=now,
                ))
                added += 1
                kept += 1
        except Exception as exc:
            logger.warning("Scheme feed sync failed (%s): %s", category, exc)
    if added > 0:
        db.commit()
    return added


@router.get("/api/govt-center/updates")
def get_auto_scheme_updates(
    lang: str = Query("all"),
    limit: int = Query(18, ge=1, le=50),
    refresh: bool = Query(False),
    db: Session = Depends(get_db),
):
    latest = db.query(GovtSchemeUpdate).order_by(desc(GovtSchemeUpdate.fetched_at)).first()
    cutoff = _utcnow() - timedelta(hours=_CACHE_TTL_HOURS)
    latest_ts = latest.fetched_at if latest else None
    if latest_ts and latest_ts.tzinfo is None:
        latest_ts = latest_ts.replace(tzinfo=timezone.utc)
    needs_sync = refresh or not latest_ts or latest_ts < cutoff

    added = 0
    if needs_sync:
        added = _sync_scheme_feeds(db)
        if added > 0 or not latest_ts:
            latest = db.query(GovtSchemeUpdate).order_by(desc(GovtSchemeUpdate.fetched_at)).first()
            latest_ts = latest.fetched_at if latest else _utcnow()

    q = db.query(GovtSchemeUpdate)
    clean_lang = (lang or "all").strip().lower()
    if clean_lang in {"hi", "en"}:
        # Show selected language + always include official PIB updates so farmers never miss central schemes
        q = q.filter((GovtSchemeUpdate.language == clean_lang) | (GovtSchemeUpdate.category == "official_pib"))

    rows = q.order_by(desc(GovtSchemeUpdate.published_ts), desc(GovtSchemeUpdate.id)).limit(limit).all()
    return {
        "count": len(rows),
        "newly_synced": added,
        "last_synced_at": latest_ts.isoformat() if latest_ts else None,
        "sources": [
            "Press Information Bureau (pib.gov.in)",
            "Filtered Government Agriculture Scheme RSS (last 30 days)",
        ],
        "updates": [
            {
                "id": r.id,
                "title": r.title,
                "source_name": r.source_name,
                "source_url": r.source_url,
                "language": r.language,
                "category": r.category,
                "is_official_pib": r.category == "official_pib",
                "published_at": r.published_at,
                "fetched_at": r.fetched_at.isoformat() if r.fetched_at else None,
            }
            for r in rows
        ],
    }
