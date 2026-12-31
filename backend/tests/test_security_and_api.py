"""Automated security & API regression tests for KRISHI DOCTOR Phase 1 Hardening.

Uses an isolated temporary SQLite database and temp upload directory so production
data (TiDB Cloud MySQL) is NEVER touched!
"""

import io
import os
import sys
import tempfile
from pathlib import Path

import pytest

# Force isolated dev/test environment BEFORE importing app modules
_TMP = tempfile.TemporaryDirectory(prefix="kd_pytest_", ignore_cleanup_errors=True)
_TMP_PATH = Path(_TMP.name)
os.environ["ENV"] = "development"
os.environ["DATABASE_URL"] = f"sqlite:///{(_TMP_PATH / 'test.db').as_posix()}"
os.environ["UPLOAD_DIR"] = str(_TMP_PATH / "uploads")
os.environ["JWT_SECRET_KEY"] = "pytest-isolated-secret-key-at-least-32-chars-long"
os.environ["GEMINI_API_KEY"] = ""  # keep tests offline & deterministic

BACKEND_DIR = Path(__file__).resolve().parent.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from fastapi.testclient import TestClient  # noqa: E402
from app import config, main, storage_service  # noqa: E402
from app.auth import create_access_token, hash_password  # noqa: E402
from app.database import SessionLocal, init_db  # noqa: E402
from app.models import ExpertProfile, Scan, User  # noqa: E402
from app.rate_limit import SlidingWindowRateLimiter, rate_limiter  # noqa: E402

init_db()
client = TestClient(main.app)


@pytest.fixture(autouse=True)
def _reset_rl():
    rate_limiter.reset_for_tests()
    yield
    rate_limiter.reset_for_tests()


def _create_user(email: str, role: str = "user", password: str = "StrongPass123!") -> tuple[int, str]:
    with SessionLocal() as db:
        existing = db.query(User).filter(User.email == email).first()
        if existing:
            return existing.id, create_access_token(existing.id, existing.email, existing.token_version or 1)
        u = User(
            name=email.split("@")[0],
            email=email,
            password_hash=hash_password(password),
            auth_provider="local",
            role=role,
            is_active=True,
            preferred_language="hi",
        )
        db.add(u)
        db.commit()
        db.refresh(u)
        return u.id, create_access_token(u.id, u.email, u.token_version or 1)


def test_health_and_security_headers():
    r = client.get("/api/health", headers={"x-forwarded-proto": "https"})
    assert r.status_code == 200
    data = r.json()
    assert data["status"] == "ok"
    assert r.headers.get("X-Content-Type-Options") == "nosniff"
    assert r.headers.get("X-Frame-Options") == "DENY"
    assert r.headers.get("Referrer-Policy") == "strict-origin-when-cross-origin"
    assert "max-age=31536000" in (r.headers.get("Strict-Transport-Security") or "")


def test_sec002_jwt_secret_fails_closed_in_production():
    with pytest.raises(RuntimeError):
        config.validate_jwt_secret("", True)
    with pytest.raises(RuntimeError):
        config.validate_jwt_secret("short-secret", True)
    with pytest.raises(RuntimeError):
        config.validate_jwt_secret("krishi-doctor-dev-secret-change-in-production-2026", True)
    strong = "a" * 40
    assert config.validate_jwt_secret(strong, True) == strong
    # Dev mode stays safe & usable
    assert bool(config.validate_jwt_secret("", False))


def test_rbac_admin_and_token_revocation():
    assert client.get("/api/admin/overview").status_code == 401
    farmer_id, farmer_tok = _create_user("farmer_rbac@test.local", role="user")
    assert client.get("/api/admin/overview", headers={"Authorization": f"Bearer {farmer_tok}"}).status_code == 403
    _, admin_tok = _create_user("admin_rbac@test.local", role="admin")
    assert client.get("/api/admin/overview", headers={"Authorization": f"Bearer {admin_tok}"}).status_code == 200

    # Revoke farmer session via token_version bump
    with SessionLocal() as db:
        u = db.query(User).filter(User.id == farmer_id).first()
        u.token_version = (u.token_version or 1) + 1
        db.commit()
    assert client.get("/api/auth/me", headers={"Authorization": f"Bearer {farmer_tok}"}).status_code == 401


def test_sec001_private_certificate_and_traversal_protection():
    exp_uid, exp_tok = _create_user("exp_priv@test.local", role="expert")
    _, other_tok = _create_user("other_farmer@test.local", role="user")
    _, admin_tok = _create_user("adm_priv@test.local", role="admin")

    cert_name = "testcert123.pdf"
    config.PRIVATE_UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    (config.PRIVATE_UPLOAD_DIR / cert_name).write_bytes(b"%PDF-1.4\n%test cert\n")

    with SessionLocal() as db:
        if not db.query(ExpertProfile).filter(ExpertProfile.user_id == exp_uid).first():
            db.add(ExpertProfile(
                user_id=exp_uid,
                name="Dr. Test",
                qualification="PhD",
                specialization="Pathology",
                certificate_filename=cert_name,
                verification_status="pending",
                is_verified=False,
            ))
            db.commit()

    # Public /uploads MUST block private/, .pdf, and traversal
    assert client.get(f"/uploads/{cert_name}").status_code == 403
    assert client.get(f"/uploads/private/{cert_name}").status_code == 403
    assert client.get("/uploads/../../etc/passwd").status_code in (400, 403, 404)

    # /api/files/private requires auth & ownership/admin
    assert client.get(f"/api/files/private/{cert_name}").status_code == 401
    assert client.get(f"/api/files/private/{cert_name}", headers={"Authorization": f"Bearer {other_tok}"}).status_code == 403
    assert client.get(f"/api/files/private/{cert_name}", headers={"Authorization": f"Bearer {exp_tok}"}).status_code == 200
    assert client.get(f"/api/files/private/{cert_name}", headers={"Authorization": f"Bearer {admin_tok}"}).status_code == 200

    # Public expert list must NOT expose private fields
    pub = client.get("/api/experts")
    assert pub.status_code == 200
    for item in pub.json().get("experts", []):
        assert item.get("certificate_url") is None
        assert item.get("phone") is None


def test_sec003_rate_limiter_coverage_and_bounded_memory():
    rl = SlidingWindowRateLimiter(max_buckets=120, redis_url="")
    for p in ["/api/scan/unified", "/api/pests/scan", "/api/nutrients/scan", "/api/assistant/rag", "/api/chat", "/api/auth/login"]:
        assert rl.match_rule(p) is not None, f"Missing rate-limit rule for {p}"

    ok1, _ = rl.check("test:ip1", 2, 60)
    ok2, _ = rl.check("test:ip1", 2, 60)
    ok3, retry = rl.check("test:ip1", 2, 60)
    assert ok1 and ok2 and (not ok3) and retry >= 1

    # Memory bound check across 300 distinct IPs
    for i in range(300):
        rl.check(f"flood:{i}", 5, 60)
    assert rl.bucket_count() <= 120

    # Endpoint returns HTTP 429 with Retry-After
    last = None
    for _ in range(12):
        last = client.post("/api/contact", json={"name": "A", "email": "a@b.co", "subject": "Hi", "message": "Hello test"})
    assert last is not None and last.status_code == 429
    assert int(last.headers.get("Retry-After", "0")) >= 1


def test_sec004_expert_password_min_8_chars():
    r = client.post(
        "/api/experts/register",
        data={
            "name": "Short Pw",
            "email": "shortpw@example.com",
            "phone": "9999999999",
            "password": "short",
            "qualification": "MSc",
            "specialization": "Agronomy",
        },
    )
    assert r.status_code == 400
    assert "8 characters" in r.json().get("detail", "")


def test_sec006_legacy_null_guest_scan_blocked():
    with SessionLocal() as db:
        s = Scan(
            user_id=None,
            guest_id=None,
            image_filename="legacy.jpg",
            status="healthy",
            prediction_key="Tomato_healthy",
            confidence=0.9,
            report_language="hi",
        )
        db.add(s)
        db.commit()
        db.refresh(s)
        sid = s.id
    assert client.get(f"/api/scans/{sid}").status_code in (401, 403)


def test_ops001_storage_service_validation_and_private_isolation():
    with pytest.raises(ValueError):
        storage_service._safe_filename("../evil.jpg")
    with pytest.raises(ValueError):
        storage_service._safe_filename("shell.php")
    url = storage_service.save_bytes("unitpriv1.pdf", b"%PDF-1.4\n%", content_type="application/pdf", private=True)
    assert url == "/api/files/private/unitpriv1.pdf"
    assert (config.PRIVATE_UPLOAD_DIR / "unitpriv1.pdf").is_file()
    pub_url = storage_service.save_bytes("unitpub1.jpg", b"\xff\xd8\xff\xe0", content_type="image/jpeg", private=False)
    assert pub_url == "/uploads/unitpub1.jpg"


    # Direct storage MIME + metadata + delete verification (OPS-001 Phase 2)
    with pytest.raises(ValueError):
        storage_service.save_bytes("bad_mime.jpg", b"abc", content_type="text/html")

    url_pub = storage_service.save_bytes("meta_leaf.jpg", b"img-data-123", content_type="image/jpeg", private=False)
    assert url_pub == "/uploads/meta_leaf.jpg"
    meta = storage_service.get_object_metadata("meta_leaf.jpg", private=False)
    assert meta is not None and meta["size_bytes"] == 12 and meta["content_type"] == "image/jpeg"
    assert storage_service.delete_object("meta_leaf.jpg", private=False) is True
    assert storage_service.get_object_metadata("meta_leaf.jpg", private=False) is None


def test_supported_languages_include_assamese_and_urdu():
    r = client.get("/api/languages")
    assert r.status_code == 200
    codes = {item["code"] for item in r.json().get("languages", [])}
    for code in ("hi", "en", "bho", "bn", "pa", "mr", "gu", "ta", "te", "kn", "ml", "or", "as", "ur", "es", "fr", "ar"):
        assert code in codes


def test_public_upload_serves_valid_public_image_only():
    (config.UPLOAD_DIR / "publeaf123.jpg").write_bytes(b"\xff\xd8\xff\xe0test")
    r = client.get("/uploads/publeaf123.jpg")
    assert r.status_code == 200
    assert client.get("/uploads/does_not_exist.jpg").status_code == 404


def test_weather_429_falls_back_to_wttr_and_caches(monkeypatch):
    from app import phase3_services

    phase3_services._WEATHER_CACHE.clear()
    phase3_services._GEO_CACHE.clear()
    calls = []

    class DummyResp:
        def __init__(self, status_code, payload):
            self.status_code = status_code
            self._payload = payload

        def json(self):
            return self._payload

        def raise_for_status(self):
            if self.status_code >= 400:
                raise RuntimeError(f"HTTP {self.status_code}")

    def fake_get(url, params=None, headers=None, timeout=10):
        calls.append(url)
        if "open-meteo.com" in url:
            return DummyResp(429, {})
        if "wttr.in" in url:
            return DummyResp(
                200,
                {
                    "current_condition": [
                        {
                            "temp_C": "24",
                            "FeelsLikeC": "25",
                            "humidity": "62",
                            "precipMM": "0.0",
                            "windspeedKmph": "9",
                            "weatherDesc": [{"value": "Clear"}],
                            "localObsDateTime": "2026-12-28 10:00 PM",
                        }
                    ],
                    "weather": [
                        {
                            "date": "2026-12-28",
                            "maxtempC": "27",
                            "mintempC": "13",
                            "hourly": [{"precipMM": "0.0", "chanceofrain": "5", "windspeedKmph": "10", "weatherDesc": [{"value": "Sunny"}]}],
                        }
                    ],
                },
            )
        raise AssertionError(f"Unexpected URL {url}")

    monkeypatch.setattr(phase3_services.requests, "get", fake_get)
    r1 = phase3_services.fetch_5day_forecast(lat=25.26, lon=83.27, lang="en")
    assert r1["source"] == "wttr.in Live Fallback API"
    assert r1["current"]["temperature"] == 24.0
    n_after_first = len(calls)

    # Second call should serve from cache (zero extra outbound requests)
    r2 = phase3_services.fetch_5day_forecast(lat=25.26, lon=83.27, lang="en")
    assert r2["cached"] is True
    assert len(calls) == n_after_first


def test_r2_s3_bucket_separation_and_strict_failure(monkeypatch):
    captured = []

    class FakeS3:
        def put_object(self, **kwargs):
            captured.append(kwargs)

        def delete_object(self, **kwargs):
            captured.append({"deleted": kwargs})

        def head_object(self, **kwargs):
            return {"ContentLength": 7, "ContentType": "application/pdf"}

        def generate_presigned_url(self, op, Params=None, ExpiresIn=300):
            return f"https://signed.example/{Params['Bucket']}/{Params['Key']}?exp={ExpiresIn}"

    monkeypatch.setattr(storage_service, "STORAGE_BACKEND", "s3")
    monkeypatch.setattr(storage_service, "S3_BUCKET", "kd-public")
    monkeypatch.setattr(storage_service, "S3_PRIVATE_BUCKET", "kd-private")
    monkeypatch.setattr(storage_service, "STORAGE_STRICT", True)
    monkeypatch.setenv("S3_ACCESS_KEY_ID", "unit-test-id")
    monkeypatch.setenv("S3_SECRET_ACCESS_KEY", "unit-test-key")
    monkeypatch.setattr(storage_service, "_s3_client", lambda: FakeS3())

    pub = storage_service.save_bytes("leaf_ok.jpg", b"\xff\xd8\xff\xe0", content_type="image/jpeg", private=False)
    priv = storage_service.save_bytes("cert_ok.pdf", b"%PDF-14", content_type="application/pdf", private=True)
    assert pub == "/uploads/leaf_ok.jpg"
    assert priv == "/api/files/private/cert_ok.pdf"
    assert captured[0]["Bucket"] == "kd-public" and captured[0]["Key"] == "leaf_ok.jpg"
    assert captured[1]["Bucket"] == "kd-private" and captured[1]["Key"] == "private/cert_ok.pdf"
    assert "kd-private" in storage_service.get_private_presigned_url("cert_ok.pdf")

    class BrokenS3:
        def put_object(self, **kwargs):
            raise RuntimeError("R2 down")

    monkeypatch.setattr(storage_service, "_s3_client", lambda: BrokenS3())
    with pytest.raises(RuntimeError, match="Persistent storage upload failed"):
        storage_service.save_bytes("fail.jpg", b"\xff\xd8\xff", content_type="image/jpeg", private=False)


def test_crop_support_registry_distinguishes_four_capabilities():
    from app.database import SessionLocal
    from app.models import CropCatalog

    with SessionLocal() as db:
        if not db.query(CropCatalog).filter_by(crop_key="chickpea").first():
            db.add(CropCatalog(crop_key="chickpea", name_en="Chickpea", name_hi="चना", category="pulse_oilseed", support_status="coming_soon"))
        if not db.query(CropCatalog).filter_by(crop_key="tomato").first():
            db.add(CropCatalog(crop_key="tomato", name_en="Tomato", name_hi="टमाटर", category="vegetable", support_status="trained"))
        db.commit()

    r_sum = client.get("/api/registry/summary")
    assert r_sum.status_code == 200
    assert "Chandauli" in r_sum.json()["pilot_region"]

    r_cp = client.get("/api/registry/crops/chickpea")
    assert r_cp.status_code == 200
    cp = r_cp.json()
    assert cp["capabilities"]["advisory_status"] == "ADVISORY ONLY"
    assert cp["capabilities"]["disease_ai_status"] == "NOT YET SUPPORTED"
    assert cp["capabilities"]["pest_ai_status"] == "EXPERIMENTAL"
    assert cp["capabilities"]["nutrient_ai_status"] == "EXPERIMENTAL"
    assert cp["is_priority_12"] is True
    assert cp["is_chandauli_pilot_crop"] is True
    assert "verified AI image diagnosis" in (cp["unsupported_message_hi"] or "")

    r_tom = client.get("/api/registry/crops/tomato")
    assert r_tom.status_code == 200
    t = r_tom.json()
    assert t["capabilities"]["disease_ai_status"] == "PARTIALLY SUPPORTED"
    assert t["disease_model"]["disease_classes_count"] == 9
    assert t["disease_model"]["has_healthy_class"] is True
    assert t["disease_model"]["field_test_accuracy_pct"] == 68.22

    # Ensure /api/catalog/crops also reports real ONNX class counts (no "0 trained classes" on Wave-2 crops)
    with SessionLocal() as db:
        for k, en, hi, cat in (
            ("apple", "Apple", "सेब", "fruit"),
            ("banana", "Banana", "केला", "fruit"),
            ("green_chilli", "Green Chilli", "हरी मिर्च", "vegetable"),
            ("peas", "Peas", "मटर", "vegetable"),
        ):
            if not db.query(CropCatalog).filter_by(crop_key=k).first():
                db.add(CropCatalog(crop_key=k, name_en=en, name_hi=hi, category=cat, support_status="trained" if k in ("apple", "banana") else "coming_soon"))
        db.commit()

    r_cat = client.get("/api/catalog/crops")
    assert r_cat.status_code == 200
    by_key = {c["crop_key"]: c for c in r_cat.json()["crops"]}
    assert by_key["apple"]["trained_classes_count"] == 4
    assert by_key["banana"]["trained_classes_count"] == 7
    assert client.get("/api/registry/crops/green_chilli").json()["is_priority_12"] is True
    assert client.get("/api/registry/crops/peas").json()["is_chandauli_pilot_crop"] is True


def test_all_fifteen_onnx_model_artifacts_present():
    model_dir = config.PROJECT_ROOT / "model"
    for fn in (
        "v3_effv2s_int8.onnx", "wave3_pests_int8.onnx", "wave4_nutrients_int8.onnx",
        "wave6a_crops_int8.onnx", "wave6b_veg_int8.onnx", "wave6c_crops_int8.onnx",
        "wave6d_crops_int8.onnx", "wave6e_crops_int8.onnx", "wave6f_crops_int8.onnx",
        "wave6g_crops_int8.onnx", "wave6h_crops_int8.onnx", "wave6i_crops_int8.onnx",
        "wave6j_crops_int8.onnx", "wave6k_crops_int8.onnx", "wave6l_crops_int8.onnx",
        "v3_class_names.json", "wave3_pest_classes.json", "wave4_nutrient_classes.json",
        "wave6a_class_names.json", "wave6a_model_card.json",
        "wave6b_class_names.json", "wave6b_model_card.json",
        "wave6c_class_names.json", "wave6c_model_card.json",
        "wave6d_class_names.json", "wave6d_model_card.json",
        "wave6e_class_names.json", "wave6e_model_card.json",
        "wave6f_class_names.json", "wave6f_model_card.json",
        "wave6g_class_names.json", "wave6g_model_card.json",
        "wave6h_class_names.json", "wave6h_model_card.json",
        "wave6i_class_names.json", "wave6i_model_card.json",
        "wave6j_class_names.json", "wave6j_model_card.json",
        "wave6k_class_names.json", "wave6k_model_card.json",
        "wave6l_class_names.json", "wave6l_model_card.json",
    ):
        assert (model_dir / fn).is_file(), f"Missing {fn}"


def test_wave6l_registry_and_catalog_dynamic_integration():
    from app.database import SessionLocal
    from app.models import CropCatalog

    r_stat = client.get("/api/wave6l/model-status")
    assert r_stat.status_code == 200
    st = r_stat.json()
    assert st["ready"] is True
    assert st["num_classes"] == 15
    assert st["crops"] == ["lentil", "lettuce", "pomegranate"]

    with SessionLocal() as db:
        for k, en, hi, cat in (
            ("lentil", "Lentil (Masoor)", "मसूर", "pulse_oilseed"),
            ("lettuce", "Lettuce", "लेट्यूस", "vegetable"),
            ("pomegranate", "Pomegranate", "अनार", "fruit"),
        ):
            if not db.query(CropCatalog).filter_by(crop_key=k).first():
                db.add(CropCatalog(crop_key=k, name_en=en, name_hi=hi, category=cat, support_status="coming_soon"))
        db.commit()

    r_cat = client.get("/api/catalog/crops")
    assert r_cat.status_code == 200
    by_key = {c["crop_key"]: c for c in r_cat.json()["crops"]}
    for k, exp_n in (("lentil", 4), ("lettuce", 6), ("pomegranate", 5)):
        assert by_key[k]["support_status"] == "trained"
        assert by_key[k]["trained_classes_count"] == exp_n
        reg = client.get(f"/api/registry/crops/{k}").json()
        assert reg["capabilities"]["disease_ai_status"] == "PARTIALLY SUPPORTED"
        assert reg["disease_model"]["model_version"] == "wave6l-effv2s-int8-15c"
        assert reg["disease_model"]["val_accuracy_pct"] == 91.48
        assert reg["disease_model"]["field_test_accuracy_pct"] is None

    r_tr = client.get("/api/transparency/models")
    assert r_tr.status_code == 200
    tr = r_tr.json()
    assert tr["summary"]["total_live_models"] == 15
    assert tr["summary"]["total_ai_classes"] == 257
    assert tr["summary"]["trained_disease_classes"] == 242
    assert len(tr["live_models"]) == 15


def test_pan_india_spray_timing_and_outbreak_radar(monkeypatch):
    from app import pan_india_routes
    from app.database import SessionLocal
    from app.models import Scan

    # 1. All 28 states + 8 UTs = 36
    rs = client.get("/api/meta/states")
    assert rs.status_code == 200
    assert rs.json()["count"] == 36

    # 2. Smart Spray Timing logic (mocked weather to avoid network flakiness)
    def fake_forecast(location=None, lat=None, lon=None, lang="hi"):
        return {
            "location": {"name": location or "Indore", "state": "Madhya Pradesh"},
            "source": "mock-weather",
            "current": {"temperature": 28, "humidity": 65},
            "forecast": [
                {"date": "2026-12-31", "description": "Rain", "temp_max": 26, "temp_min": 18, "rain_probability": 80, "rain_mm": 6.5, "wind_max_kmh": 12},
                {"date": "2027-01-01", "description": "Clear", "temp_max": 27, "temp_min": 15, "rain_probability": 10, "rain_mm": 0.0, "wind_max_kmh": 8},
                {"date": "2027-01-02", "description": "Windy", "temp_max": 29, "temp_min": 16, "rain_probability": 5, "rain_mm": 0.0, "wind_max_kmh": 24},
            ],
        }

    monkeypatch.setattr(pan_india_routes, "fetch_5day_forecast", fake_forecast)
    rsp = client.get("/api/spray-timing?location=Indore&state=Madhya+Pradesh&lang=en")
    assert rsp.status_code == 200
    sp = rsp.json()
    assert sp["today"]["status"] == "avoid_rain"
    assert sp["best_next_window"]["date"] == "2027-01-01"
    assert sp["days"][2]["status"] == "avoid_wind"

    # 3. Outbreak Alert Radar aggregates real DB scans only (zero fabricated alerts)
    with SessionLocal() as db:
        db.add(Scan(image_filename="radar1.jpg", crop_key="tomato", crop_name="Tomato", prediction_key="Tomato_Late_blight", disease_name="Late Blight", status="diseased", location_name="Pune, Maharashtra"))
        db.add(Scan(image_filename="radar2.jpg", crop_key="tomato", crop_name="Tomato", prediction_key="Tomato_Late_blight", disease_name="Late Blight", status="diseased", location_name="Pune, Maharashtra"))
        db.commit()

    rr = client.get("/api/outbreak-radar?state=Maharashtra&district=Pune&days=14&lang=en")
    assert rr.status_code == 200
    rd = rr.json()
    assert rd["scope"] == "pan_india"
    assert rd["summary"]["regional_cases"] >= 2
    assert rd["regional_alerts"][0]["alert_level"] in {"watch", "high"}

    # Empty district returns honest 0 (never fake alerts)
    rr_empty = client.get("/api/outbreak-radar?district=ZZZNoSuchDistrict999&days=14&lang=en")
    assert rr_empty.status_code == 200
    assert rr_empty.json()["summary"]["regional_cases"] == 0
    assert rr_empty.json()["summary"]["overall_level"] == "none"


def test_wave6i_registry_and_catalog_dynamic_integration():
    from app.database import SessionLocal
    from app.models import CropCatalog

    r_stat = client.get("/api/wave6i/model-status")
    assert r_stat.status_code == 200
    st = r_stat.json()
    assert st["ready"] is True
    assert st["num_classes"] == 4
    assert st["crops"] == ["rubber"]

    with SessionLocal() as db:
        if not db.query(CropCatalog).filter_by(crop_key="rubber").first():
            db.add(CropCatalog(crop_key="rubber", name_en="Rubber", name_hi="रबर", category="cash_crop", support_status="coming_soon"))
            db.commit()

    r_cat = client.get("/api/catalog/crops")
    assert r_cat.status_code == 200
    by_key = {c["crop_key"]: c for c in r_cat.json()["crops"]}
    assert by_key["rubber"]["support_status"] == "trained"
    assert by_key["rubber"]["trained_classes_count"] == 4
    reg = client.get("/api/registry/crops/rubber").json()
    assert reg["capabilities"]["disease_ai_status"] == "PARTIALLY SUPPORTED"
    assert reg["disease_model"]["model_version"] == "wave6i-effv2s-int8-4c"
    assert reg["disease_model"]["val_accuracy_pct"] == 100.0
    assert reg["disease_model"]["field_test_accuracy_pct"] is None


def test_wave6h_registry_and_catalog_dynamic_integration():
    from app.database import SessionLocal
    from app.models import CropCatalog

    r_stat = client.get("/api/wave6h/model-status")
    assert r_stat.status_code == 200
    st = r_stat.json()
    assert st["ready"] is True
    assert st["num_classes"] == 15
    assert st["crops"] == ["litchi", "peas"]

    with SessionLocal() as db:
        for k, en, hi, cat in (
            ("litchi", "Litchi (Lychee)", "लीची", "fruit"),
            ("peas", "Peas (Matar)", "मटर", "vegetable"),
        ):
            if not db.query(CropCatalog).filter_by(crop_key=k).first():
                db.add(CropCatalog(crop_key=k, name_en=en, name_hi=hi, category=cat, support_status="coming_soon"))
        db.commit()

    r_cat = client.get("/api/catalog/crops")
    assert r_cat.status_code == 200
    by_key = {c["crop_key"]: c for c in r_cat.json()["crops"]}
    for k, exp_n in (("litchi", 6), ("peas", 9)):
        assert by_key[k]["support_status"] == "trained"
        assert by_key[k]["trained_classes_count"] == exp_n
        reg = client.get(f"/api/registry/crops/{k}").json()
        assert reg["capabilities"]["disease_ai_status"] == "PARTIALLY SUPPORTED"
        assert reg["disease_model"]["model_version"] == "wave6h-effv2s-int8-15c"
        assert reg["disease_model"]["val_accuracy_pct"] == 99.37
        assert reg["disease_model"]["field_test_accuracy_pct"] is None


def test_wave6g_registry_and_catalog_dynamic_integration():
    from app.database import SessionLocal
    from app.models import CropCatalog

    r_stat = client.get("/api/wave6g/model-status")
    assert r_stat.status_code == 200
    st = r_stat.json()
    assert st["ready"] is True
    assert st["num_classes"] == 15
    assert st["crops"] == ["aloe_vera", "broccoli", "green_gram", "pigeon_pea"]

    with SessionLocal() as db:
        for k, en, hi, cat in (
            ("aloe_vera", "Aloe Vera", "एलोवेरा", "spice_other"),
            ("broccoli", "Broccoli", "ब्रोकली", "vegetable"),
            ("green_gram", "Green Gram (Moong)", "मूंग", "pulse_oilseed"),
            ("pigeon_pea", "Pigeon Pea (Arhar / Tur)", "अरहर / तुअर", "pulse_oilseed"),
        ):
            if not db.query(CropCatalog).filter_by(crop_key=k).first():
                db.add(CropCatalog(crop_key=k, name_en=en, name_hi=hi, category=cat, support_status="coming_soon"))
        db.commit()

    r_cat = client.get("/api/catalog/crops")
    assert r_cat.status_code == 200
    by_key = {c["crop_key"]: c for c in r_cat.json()["crops"]}
    for k, exp_n in (("aloe_vera", 5), ("broccoli", 3), ("green_gram", 3), ("pigeon_pea", 4)):
        assert by_key[k]["support_status"] == "trained"
        assert by_key[k]["trained_classes_count"] == exp_n
        reg = client.get(f"/api/registry/crops/{k}").json()
        assert reg["capabilities"]["disease_ai_status"] == "PARTIALLY SUPPORTED"
        assert reg["disease_model"]["model_version"] == "wave6g-effv2s-int8-15c"
        assert reg["disease_model"]["val_accuracy_pct"] == 86.79
        assert reg["disease_model"]["field_test_accuracy_pct"] is None


def test_wave6f_registry_and_catalog_dynamic_integration():
    from app.database import SessionLocal
    from app.models import CropCatalog

    r_stat = client.get("/api/wave6f/model-status")
    assert r_stat.status_code == 200
    st = r_stat.json()
    assert st["ready"] is True
    assert st["num_classes"] == 10
    assert st["crops"] == ["sesame", "sorghum"]

    with SessionLocal() as db:
        for k, en, hi, cat in (
            ("sesame", "Sesame (Til)", "तिल", "pulse_oilseed"),
            ("sorghum", "Sorghum (Jowar)", "ज्वार", "food_grain"),
        ):
            if not db.query(CropCatalog).filter_by(crop_key=k).first():
                db.add(CropCatalog(crop_key=k, name_en=en, name_hi=hi, category=cat, support_status="coming_soon"))
        db.commit()

    r_cat = client.get("/api/catalog/crops")
    assert r_cat.status_code == 200
    by_key = {c["crop_key"]: c for c in r_cat.json()["crops"]}
    for k, exp_n in (("sesame", 4), ("sorghum", 6)):
        assert by_key[k]["support_status"] == "trained"
        assert by_key[k]["trained_classes_count"] == exp_n
        reg = client.get(f"/api/registry/crops/{k}").json()
        assert reg["capabilities"]["disease_ai_status"] == "PARTIALLY SUPPORTED"
        assert reg["disease_model"]["model_version"] == "wave6f-effv2s-int8-10c"
        assert reg["disease_model"]["val_accuracy_pct"] == 98.49
        assert reg["disease_model"]["field_test_accuracy_pct"] is None


def test_wave6e_registry_and_catalog_dynamic_integration():
    from app.database import SessionLocal
    from app.models import CropCatalog

    r_stat = client.get("/api/wave6e/model-status")
    assert r_stat.status_code == 200
    st = r_stat.json()
    assert st["ready"] is True
    assert st["num_classes"] == 12
    assert st["crops"] == ["coffee", "mustard", "spinach"]

    with SessionLocal() as db:
        for k, en, hi, cat in (
            ("coffee", "Coffee", "कॉफ़ी", "cash_crop"),
            ("mustard", "Mustard (Sarson)", "सरसों", "pulse_oilseed"),
            ("spinach", "Spinach (Palak)", "पालक", "vegetable"),
        ):
            if not db.query(CropCatalog).filter_by(crop_key=k).first():
                db.add(CropCatalog(crop_key=k, name_en=en, name_hi=hi, category=cat, support_status="coming_soon"))
        db.commit()

    r_cat = client.get("/api/catalog/crops")
    assert r_cat.status_code == 200
    by_key = {c["crop_key"]: c for c in r_cat.json()["crops"]}
    for k, exp_n in (("coffee", 3), ("mustard", 4), ("spinach", 5)):
        assert by_key[k]["support_status"] == "trained"
        assert by_key[k]["trained_classes_count"] == exp_n
        reg = client.get(f"/api/registry/crops/{k}").json()
        assert reg["capabilities"]["disease_ai_status"] == "PARTIALLY SUPPORTED"
        assert reg["disease_model"]["model_version"] == "wave6e-effv2s-int8-12c"
        assert reg["disease_model"]["val_accuracy_pct"] == 78.39
        assert reg["disease_model"]["field_test_accuracy_pct"] == 8.0


def test_wave6d_registry_and_catalog_dynamic_integration():
    from app.database import SessionLocal
    from app.models import CropCatalog

    r_stat = client.get("/api/wave6d/model-status")
    assert r_stat.status_code == 200
    st = r_stat.json()
    assert st["ready"] is True
    assert st["num_classes"] == 12
    assert st["crops"] == ["onion", "pineapple", "turmeric", "watermelon"]

    with SessionLocal() as db:
        for k, en, hi, cat in (
            ("onion", "Onion", "प्याज़", "vegetable"),
            ("pineapple", "Pineapple", "अनानास", "fruit"),
            ("turmeric", "Turmeric (Haldi)", "हल्दी", "spice_other"),
            ("watermelon", "Watermelon", "तरबूज", "fruit"),
        ):
            if not db.query(CropCatalog).filter_by(crop_key=k).first():
                db.add(CropCatalog(crop_key=k, name_en=en, name_hi=hi, category=cat, support_status="coming_soon"))
        db.commit()

    r_cat = client.get("/api/catalog/crops")
    assert r_cat.status_code == 200
    by_key = {c["crop_key"]: c for c in r_cat.json()["crops"]}
    for k, exp_n in (("onion", 2), ("pineapple", 2), ("turmeric", 4), ("watermelon", 4)):
        assert by_key[k]["support_status"] == "trained"
        assert by_key[k]["trained_classes_count"] == exp_n
        reg = client.get(f"/api/registry/crops/{k}").json()
        assert reg["capabilities"]["disease_ai_status"] == "PARTIALLY SUPPORTED"
        assert reg["disease_model"]["model_version"] == "wave6d-effv2s-int8-12c"
        assert reg["disease_model"]["val_accuracy_pct"] == 98.89
        assert reg["disease_model"]["field_test_accuracy_pct"] == 57.89


def test_wave6c_registry_and_catalog_dynamic_integration():
    from app.database import SessionLocal
    from app.models import CropCatalog

    r_stat = client.get("/api/wave6c/model-status")
    assert r_stat.status_code == 200
    st = r_stat.json()
    assert st["ready"] is True
    assert st["num_classes"] == 24
    assert st["crops"] == ["black_gram", "coconut", "jute", "sunflower", "tea"]

    with SessionLocal() as db:
        for k, en, hi, cat in (
            ("black_gram", "Black Gram (Urad)", "उड़द", "pulse_oilseed"),
            ("coconut", "Coconut", "नारियल", "fruit"),
            ("jute", "Jute", "जूट / पटसन", "cash_crop"),
            ("sunflower", "Sunflower", "सूरजमुखी", "pulse_oilseed"),
            ("tea", "Tea", "चाय", "cash_crop"),
        ):
            if not db.query(CropCatalog).filter_by(crop_key=k).first():
                db.add(CropCatalog(crop_key=k, name_en=en, name_hi=hi, category=cat, support_status="coming_soon"))
        db.commit()

    r_cat = client.get("/api/catalog/crops")
    assert r_cat.status_code == 200
    by_key = {c["crop_key"]: c for c in r_cat.json()["crops"]}
    for k, exp_n in (("black_gram", 5), ("coconut", 5), ("jute", 3), ("sunflower", 5), ("tea", 6)):
        assert by_key[k]["support_status"] == "trained"
        assert by_key[k]["trained_classes_count"] == exp_n
        reg = client.get(f"/api/registry/crops/{k}").json()
        assert reg["capabilities"]["disease_ai_status"] == "PARTIALLY SUPPORTED"
        assert reg["disease_model"]["model_version"] == "wave6c-effv2s-int8-24c"
        assert reg["disease_model"]["val_accuracy_pct"] == 97.26
        assert reg["disease_model"]["field_test_accuracy_pct"] is None


def test_wave6b_registry_and_catalog_dynamic_integration():
    from app.database import SessionLocal
    from app.models import CropCatalog

    r_stat = client.get("/api/wave6b/model-status")
    assert r_stat.status_code == 200
    st = r_stat.json()
    assert st["ready"] is True
    assert st["num_classes"] == 40
    assert len(st["crops"]) == 11

    with SessionLocal() as db:
        for k, en, hi, cat in (
            ("brinjal", "Brinjal / Eggplant", "बैंगन", "vegetable"),
            ("okra", "Okra (Bhindi)", "भिंडी", "vegetable"),
            ("green_chilli", "Green Chilli", "हरी मिर्च", "vegetable"),
            ("cauliflower", "Cauliflower", "फूलगोभी", "vegetable"),
            ("cabbage", "Cabbage", "पत्तागोभी", "vegetable"),
            ("cucumber", "Cucumber", "खीरा", "vegetable"),
            ("bottle_gourd", "Bottle Gourd (Lauki)", "लौकी", "vegetable"),
            ("bitter_gourd", "Bitter Gourd (Karela)", "करेला", "vegetable"),
            ("ridge_gourd", "Ridge Gourd (Turai)", "तोरई", "vegetable"),
            ("radish", "Radish", "मूली", "vegetable"),
            ("beans", "Common Beans", "सेम / बीन्स", "vegetable"),
        ):
            if not db.query(CropCatalog).filter_by(crop_key=k).first():
                db.add(CropCatalog(crop_key=k, name_en=en, name_hi=hi, category=cat, support_status="coming_soon"))
        db.commit()

    r_cat = client.get("/api/catalog/crops")
    assert r_cat.status_code == 200
    by_key = {c["crop_key"]: c for c in r_cat.json()["crops"]}
    for k, exp_n in (("brinjal", 5), ("okra", 3), ("green_chilli", 4), ("cauliflower", 3), ("cabbage", 4), ("cucumber", 4), ("beans", 3), ("radish", 3)):
        assert by_key[k]["support_status"] == "trained"
        assert by_key[k]["trained_classes_count"] == exp_n
        reg = client.get(f"/api/registry/crops/{k}").json()
        assert reg["capabilities"]["disease_ai_status"] == "PARTIALLY SUPPORTED"
        assert reg["disease_model"]["model_version"] == "wave6b-effv2s-int8-40c"
        assert reg["disease_model"]["val_accuracy_pct"] == 90.89
        assert reg["disease_model"]["field_test_accuracy_pct"] == 67.92


def test_onnx_lru_pool_evicts_oldest_session():
    from pathlib import Path
    from app import onnx_pool

    onnx_pool.clear_pool_for_tests()
    old_max = onnx_pool.MAX_ORT_SESSIONS
    try:
        onnx_pool.MAX_ORT_SESSIONS = 2
        onnx_pool.get_ort_session("m1", Path("m1.onnx"), factory=lambda p: {"id": p.name})
        onnx_pool.get_ort_session("m2", Path("m2.onnx"), factory=lambda p: {"id": p.name})
        onnx_pool.get_ort_session("m1", Path("m1.onnx"), factory=lambda p: {"id": p.name})  # touch m1
        onnx_pool.get_ort_session("m3", Path("m3.onnx"), factory=lambda p: {"id": p.name})  # evicts m2
        st = onnx_pool.pool_stats()
        assert st["loaded_count"] == 2
        assert st["loaded_keys"] == ["m1", "m3"]
    finally:
        onnx_pool.MAX_ORT_SESSIONS = old_max
        onnx_pool.clear_pool_for_tests()


def test_wave6a_registry_and_catalog_dynamic_integration():
    from app.database import SessionLocal
    from app.models import CropCatalog

    r_stat = client.get("/api/wave6a/model-status")
    assert r_stat.status_code == 200
    st = r_stat.json()
    assert st["ready"] is True
    assert st["num_classes"] == 21
    assert st["crops"] == ["cotton", "groundnut", "sugarcane", "wheat"]

    with SessionLocal() as db:
        for k, en, hi, cat in (
            ("wheat", "Wheat", "गेहूं", "food_grain"),
            ("sugarcane", "Sugarcane", "गन्ना", "cash_crop"),
            ("cotton", "Cotton", "कपास", "cash_crop"),
            ("groundnut", "Groundnut (Peanut)", "मूंगफली", "pulse_oilseed"),
        ):
            if not db.query(CropCatalog).filter_by(crop_key=k).first():
                db.add(CropCatalog(crop_key=k, name_en=en, name_hi=hi, category=cat, support_status="coming_soon"))
        db.commit()

    r_cat = client.get("/api/catalog/crops")
    assert r_cat.status_code == 200
    by_key = {c["crop_key"]: c for c in r_cat.json()["crops"]}
    for k, exp_n in (("wheat", 3), ("sugarcane", 8), ("cotton", 5), ("groundnut", 5)):
        assert by_key[k]["support_status"] == "trained"
        assert by_key[k]["trained_classes_count"] == exp_n
        reg = client.get(f"/api/registry/crops/{k}").json()
        assert reg["capabilities"]["disease_ai_status"] == "PARTIALLY SUPPORTED"
        assert reg["disease_model"]["model_version"] == "wave6a-effv2s-int8-21c"
        assert reg["disease_model"]["val_accuracy_pct"] == 98.86
        assert reg["disease_model"]["field_test_accuracy_pct"] == 50.0
