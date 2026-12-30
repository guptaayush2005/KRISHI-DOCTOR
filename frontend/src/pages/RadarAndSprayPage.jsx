import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  AlertTriangle,
  Camera,
  CheckCircle2,
  CloudRain,
  MapPin,
  Navigation,
  ShieldCheck,
  Sun,
  Wind,
} from 'lucide-react';
import { api } from '../services/api';
import { useLanguage } from '../context/LanguageContext';

const SPRAY_STYLE = {
  good: { bg: '#f0fdf4', border: '#86efac', color: '#166534', icon: CheckCircle2 },
  timing_careful: { bg: '#fffbeb', border: '#fde68a', color: '#92400e', icon: Sun },
  avoid_rain: { bg: '#fef2f2', border: '#fecaca', color: '#991b1b', icon: CloudRain },
  avoid_wind: { bg: '#fef2f2', border: '#fecaca', color: '#991b1b', icon: Wind },
};

const LEVEL_BADGE = {
  high: 'badge-danger',
  watch: 'badge-warning',
  low: 'badge-neutral',
  none: 'badge-healthy',
};

export default function RadarAndSprayPage() {
  const { language } = useLanguage();
  const hi = language === 'hi' || language === 'bho';

  const [states, setStates] = useState([]);
  const [selectedState, setSelectedState] = useState('');
  const [district, setDistrict] = useState('');
  const [days, setDays] = useState(14);
  const [spray, setSpray] = useState(null);
  const [radar, setRadar] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const loadRadarOnly = (st = selectedState, dist = district, d = days) => {
    api
      .outbreakRadar({ state: st, district: dist, days: d, lang: language })
      .then((res) => {
        setRadar(res);
        if (Array.isArray(res.states) && res.states.length > 0) setStates(res.states);
      })
      .catch(() => {});
  };

  useEffect(() => {
    loadRadarOnly('', '', days);
  }, [language]);

  const handleCheck = async ({ useGps = false } = {}) => {
    setError('');
    setLoading(true);
    try {
      let sprayParams = { location: district.trim(), state: selectedState, lang: language };
      if (useGps) {
        if (!navigator.geolocation) {
          throw new Error(hi ? 'आपके डिवाइस में GPS उपलब्ध नहीं है।' : 'Geolocation is not supported on this device.');
        }
        const pos = await new Promise((resolve, reject) =>
          navigator.geolocation.getCurrentPosition(resolve, reject, { enableHighAccuracy: true, timeout: 10000 })
        );
        sprayParams = { lat: pos.coords.latitude, lon: pos.coords.longitude, lang: language };
      } else if (!district.trim() && !selectedState) {
        throw new Error(hi ? 'कृपया अपना ज़िला / शहर या राज्य चुनें, या GPS दबाएँ।' : 'Enter your district/city, select a state, or click Use GPS.');
      }

      const [spRes, rdRes] = await Promise.all([
        api.sprayTiming(sprayParams),
        api.outbreakRadar({
          state: selectedState,
          district: useGps ? '' : district.trim(),
          days,
          lang: language,
        }),
      ]);
      setSpray(spRes);
      setRadar(rdRes);
      if (useGps && spRes?.location?.name) {
        setDistrict(spRes.location.name);
        if (spRes.location.state) setSelectedState(spRes.location.state);
        loadRadarOnly(spRes.location.state || '', spRes.location.name, days);
      }
    } catch (err) {
      setError(err.message || (hi ? 'जानकारी लोड नहीं हो सकी।' : 'Could not fetch regional data.'));
    } finally {
      setLoading(false);
    }
  };

  const todayMeta = spray?.today ? (SPRAY_STYLE[spray.today.status] || SPRAY_STYLE.good) : null;
  const TodayIcon = todayMeta?.icon || CheckCircle2;

  return (
    <div className="container section">
      <div className="section-header" style={{ marginBottom: 20 }}>
        <span className="section-eyebrow">
          <MapPin size={14} /> {hi ? 'पूरे भारत के लिए — हर राज्य व ज़िला' : 'Pan-India • Every State & District'}
        </span>
        <h1 className="section-title">
          {hi ? 'स्मार्ट छिड़काव समय व रोग अलर्ट रडार' : 'Smart Spray Timing & Outbreak Radar'}
        </h1>
        <p className="section-subtitle">
          {hi
            ? 'अपने ज़िले के लाइव मौसम से जानें कब छिड़काव करना सुरक्षित है, और अपने क्षेत्र में रिपोर्ट की गई असली फसल बीमारियों का अलर्ट देखें।'
            : 'Live weather-backed spray windows for your district paired with real anonymized regional disease scan alerts across India.'}
        </p>
      </div>

      {/* PAN-INDIA LOCATION PICKER */}
      <div className="card" style={{ marginBottom: 20 }}>
        <div className="grid-3" style={{ gap: 12, alignItems: 'end' }}>
          <div>
            <label htmlFor="radar-state" style={{ display: 'block', fontSize: '0.84rem', fontWeight: 600, marginBottom: 6 }}>
              {hi ? 'राज्य / केंद्र शासित प्रदेश' : 'State / UT'}
            </label>
            <select
              id="radar-state"
              className="input"
              value={selectedState}
              onChange={(e) => setSelectedState(e.target.value)}
            >
              <option value="">{hi ? 'सभी राज्य (Pan-India)' : 'All States (Pan-India)'}</option>
              {states.map((st) => (
                <option key={st} value={st}>{st}</option>
              ))}
            </select>
          </div>
          <div>
            <label htmlFor="radar-district" style={{ display: 'block', fontSize: '0.84rem', fontWeight: 600, marginBottom: 6 }}>
              {hi ? 'ज़िला / शहर / गांव' : 'District / City / Town'}
            </label>
            <input
              id="radar-district"
              type="text"
              className="input"
              value={district}
              onChange={(e) => setDistrict(e.target.value)}
              placeholder={hi ? 'जैसे: Varanasi, Indore, Pune, Karnal' : 'e.g. Varanasi, Indore, Pune, Karnal'}
            />
          </div>
          <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
            <button type="button" className="btn btn-primary" disabled={loading} onClick={() => handleCheck({ useGps: false })}>
              <MapPin size={16} /> <span>{loading ? (hi ? 'जांच जारी...' : 'Checking...') : (hi ? 'चेक करें' : 'Check District')}</span>
            </button>
            <button type="button" className="btn btn-outline" disabled={loading} onClick={() => handleCheck({ useGps: true })}>
              <Navigation size={16} /> <span>{hi ? 'मेरा GPS' : 'Use GPS'}</span>
            </button>
          </div>
        </div>
        {error && <div className="alert alert-danger" style={{ marginTop: 12 }}>{error}</div>}
      </div>

      {/* SMART SPRAY TIMING RESULT */}
      {spray && spray.today && (
        <div className="card" style={{ marginBottom: 20, borderColor: todayMeta.border, background: todayMeta.bg }}>
          <div style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'space-between', gap: 12, alignItems: 'center', marginBottom: 14 }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
              <TodayIcon size={28} color={todayMeta.color} />
              <div>
                <div style={{ fontSize: '0.78rem', fontWeight: 700, color: todayMeta.color }}>
                  {spray.location?.name}{spray.location?.state ? `, ${spray.location.state}` : ''} • {spray.source}
                </div>
                <h2 style={{ margin: 0, fontSize: '1.22rem', color: todayMeta.color }}>
                  {hi ? 'आज का निर्णय: ' : "Today's Verdict: "}{spray.today.badge}
                </h2>
              </div>
            </div>
            <span className="badge badge-neutral" style={{ background: '#fff' }}>
              {spray.today.best_window}
            </span>
          </div>

          <p style={{ margin: '0 0 14px', fontSize: '0.94rem', color: '#1f2937' }}>{spray.today.reason}</p>

          {spray.best_next_window && spray.today.status.startsWith('avoid') && (
            <div className="alert alert-info" style={{ marginBottom: 14 }}>
              <CheckCircle2 size={18} style={{ flexShrink: 0 }} />
              <span>
                {hi
                  ? `अगला अनुकूल दिन: ${spray.best_next_window.date} — ${spray.best_next_window.best_window}`
                  : `Next suitable spray window: ${spray.best_next_window.date} — ${spray.best_next_window.best_window}`}
              </span>
            </div>
          )}

          <div className="grid-3" style={{ gap: 10 }}>
            {(spray.days || []).map((d) => {
              const sm = SPRAY_STYLE[d.status] || SPRAY_STYLE.good;
              return (
                <div key={d.date} style={{ background: '#fff', border: `1px solid ${sm.border}`, borderRadius: 12, padding: 12 }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 6 }}>
                    <strong style={{ fontSize: '0.88rem' }}>{d.date}</strong>
                    <span style={{ fontSize: '0.72rem', fontWeight: 700, color: sm.color }}>{d.badge}</span>
                  </div>
                  <div style={{ fontSize: '0.8rem', color: 'var(--color-text-secondary)', marginBottom: 4 }}>
                    🌡️ {d.temp_min ?? '—'}–{d.temp_max ?? '—'}°C • 🌧️ {d.rain_probability ?? 0}% ({d.rain_mm ?? 0} mm) • 💨 {d.wind_max_kmh ?? 0} km/h
                  </div>
                  <div style={{ fontSize: '0.78rem', color: sm.color, fontWeight: 600 }}>{d.best_window}</div>
                </div>
              );
            })}
          </div>
          <p style={{ margin: '12px 0 0', fontSize: '0.78rem', color: 'var(--color-text-muted)' }}>{spray.disclaimer}</p>
        </div>
      )}

      {/* OUTBREAK ALERT RADAR */}
      <div className="grid-2" style={{ gap: 16 }}>
        <div className="card">
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 10, marginBottom: 12 }}>
            <h2 style={{ margin: 0, fontSize: '1.08rem', color: 'var(--color-primary)', display: 'flex', alignItems: 'center', gap: 6 }}>
              <AlertTriangle size={18} /> {hi ? 'क्षेत्रीय रोग अलर्ट (आपके ज़िले में)' : 'Regional Outbreak Alerts'}
            </h2>
            <select
              className="input"
              style={{ width: 'auto', padding: '4px 8px', fontSize: '0.8rem' }}
              value={days}
              onChange={(e) => {
                const nd = Number(e.target.value);
                setDays(nd);
                loadRadarOnly(selectedState, district, nd);
              }}
            >
              <option value={7}>{hi ? '7 दिन' : '7 days'}</option>
              <option value={14}>{hi ? '14 दिन' : '14 days'}</option>
              <option value={30}>{hi ? '30 दिन' : '30 days'}</option>
            </select>
          </div>

          {radar?.regional_alerts?.length > 0 ? (
            <div style={{ display: 'grid', gap: 10 }}>
              {radar.regional_alerts.map((a, idx) => (
                <div key={idx} style={{ border: '1px solid var(--color-border)', borderRadius: 12, padding: 12 }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', gap: 8, marginBottom: 4 }}>
                    <strong>{a.crop_name} — {a.disease_name}</strong>
                    <span className={`badge ${LEVEL_BADGE[a.alert_level] || 'badge-neutral'}`}>
                      {a.cases} {hi ? 'मामले' : 'cases'}
                    </span>
                  </div>
                  <div style={{ fontSize: '0.82rem', color: 'var(--color-text-secondary)' }}>{a.advice}</div>
                </div>
              ))}
            </div>
          ) : (
            <div className="alert alert-info" style={{ alignItems: 'flex-start' }}>
              <ShieldCheck size={18} style={{ flexShrink: 0, marginTop: 2 }} />
              <div>
                <strong>{hi ? 'अभी कोई रोग अलर्ट दर्ज नहीं है' : 'No active outbreak reports yet'}</strong>
                <p style={{ margin: '4px 0 10px', fontSize: '0.86rem' }}>
                  {hi
                    ? 'हम नकली अलर्ट कभी नहीं दिखाते। जैसे-जैसे आपके ज़िले के किसान लोकेशन के साथ फसल स्कैन करेंगे, यहाँ असली अलर्ट अपने-आप दिखेंगे।'
                    : 'We never show fabricated alerts. As farmers scan crops with location enabled, real anonymized alerts appear here automatically.'}
                </p>
                <Link to="/unified-scan" className="btn btn-primary btn-sm">
                  <Camera size={14} /> <span>{hi ? 'अपनी फसल स्कैन करें' : 'Scan Your Crop'}</span>
                </Link>
              </div>
            </div>
          )}
        </div>

        <div className="card">
          <h2 style={{ margin: '0 0 12px', fontSize: '1.08rem', color: 'var(--color-primary)', display: 'flex', alignItems: 'center', gap: 6 }}>
            <MapPin size={18} /> {hi ? 'अखिल भारतीय सक्रिय हॉटस्पॉट (Pan-India)' : 'Pan-India Active Hotspots'}
          </h2>
          {radar?.pan_india_hotspots?.length > 0 ? (
            <div style={{ display: 'grid', gap: 8 }}>
              {radar.pan_india_hotspots.map((h, idx) => (
                <div key={idx} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 10, padding: '8px 12px', borderRadius: 10, background: 'var(--color-bg)' }}>
                  <div>
                    <strong style={{ fontSize: '0.9rem' }}>{h.location}</strong>
                    <div style={{ fontSize: '0.78rem', color: 'var(--color-text-secondary)' }}>
                      {h.crop_name} • {h.disease_name}
                    </div>
                  </div>
                  <span className={`badge ${LEVEL_BADGE[h.alert_level] || 'badge-neutral'}`}>
                    {h.cases}
                  </span>
                </div>
              ))}
            </div>
          ) : (
            <p style={{ margin: 0, fontSize: '0.88rem', color: 'var(--color-text-secondary)' }}>
              {hi
                ? 'पिछले चुने गए दिनों में किसी ज़िले से जियो-टैग्ड रोग स्कैन नहीं मिला। डेटा जुड़ते ही सभी राज्यों के हॉटस्पॉट यहाँ दिखेंगे।'
                : 'No geo-tagged diseased scans recorded across India in this time window yet.'}
            </p>
          )}
          <p style={{ margin: '12px 0 0', fontSize: '0.76rem', color: 'var(--color-text-muted)' }}>
            {radar?.honesty_note}
          </p>
        </div>
      </div>
    </div>
  );
}
