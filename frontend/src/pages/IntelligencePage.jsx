import { useEffect, useState } from 'react';
import { AlertTriangle, CloudRain, Compass, Droplets, FlaskConical, MapPin, ShieldCheck, Sparkles, Wind } from 'lucide-react';
import { api } from '../services/api';
import { useLanguage } from '../context/LanguageContext';

export default function IntelligencePage() {
  const { language } = useLanguage();
  const hi = language !== 'en';
  const [tab, setTab] = useState('weather');

  // Weather state
  const [wLocation, setWLocation] = useState('');
  const [forecast, setForecast] = useState(null);
  const [wLoading, setWLoading] = useState(false);
  const [wError, setWError] = useState('');

  // Advisory state
  const [advForm, setAdvForm] = useState({ crop_type: 'Tomato', soil_type: 'Loamy', location: '', season: 'Rabi', growth_stage: 'Vegetative', question: '' });
  const [advResult, setAdvResult] = useState(null);
  const [advLoading, setAdvLoading] = useState(false);

  // Soil state
  const [soilForm, setSoilForm] = useState({ soil_type: 'Loamy', ph: '6.5', nitrogen: '', phosphorus: '', potassium: '', organic_carbon: '', location: '' });
  const [soilResult, setSoilResult] = useState(null);
  const [soilHistory, setSoilHistory] = useState([]);
  const [soilLoading, setSoilLoading] = useState(false);

  useEffect(() => {
    api.listSoilReports().then((res) => setSoilHistory(res.reports || [])).catch(() => {});
  }, []);

  const fetchForecast = async ({ loc, lat, lon }) => {
    setWLoading(true);
    setWError('');
    try {
      const data = await api.weatherForecast({ location: loc, lat, lon, lang: language });
      setForecast(data);
    } catch (e) {
      setWError(e.message);
    } finally {
      setWLoading(false);
    }
  };

  const handleUseGps = () => {
    if (!navigator.geolocation) {
      setWError(hi ? 'इस डिवाइस पर GPS उपलब्ध नहीं है।' : 'Geolocation not supported.');
      return;
    }
    navigator.geolocation.getCurrentPosition(
      (pos) => fetchForecast({ lat: pos.coords.latitude, lon: pos.coords.longitude }),
      () => setWError(hi ? 'लोकेशन अनुमति अस्वीकार हुई। कृपया जिले का नाम लिखें।' : 'Location permission denied. Enter your district name.')
    );
  };

  const handleAdvisory = async (e) => {
    e.preventDefault();
    setAdvLoading(true);
    try {
      const res = await api.smartAdvisory({ ...advForm, language });
      setAdvResult(res);
    } catch {
      // handled visually
    } finally {
      setAdvLoading(false);
    }
  };

  const handleSoil = async (e) => {
    e.preventDefault();
    setSoilLoading(true);
    try {
      const res = await api.analyzeSoil({
        soil_type: soilForm.soil_type,
        ph: Number(soilForm.ph),
        nitrogen: soilForm.nitrogen ? Number(soilForm.nitrogen) : null,
        phosphorus: soilForm.phosphorus ? Number(soilForm.phosphorus) : null,
        potassium: soilForm.potassium ? Number(soilForm.potassium) : null,
        organic_carbon: soilForm.organic_carbon ? Number(soilForm.organic_carbon) : null,
        location: soilForm.location || null,
        language,
      });
      setSoilResult(res);
      api.listSoilReports().then((r) => setSoilHistory(r.reports || [])).catch(() => {});
    } finally {
      setSoilLoading(false);
    }
  };

  return (
    <div className="container section">
      <div className="section-header" style={{ marginBottom: 20 }}>
        <span className="section-eyebrow"><Sparkles size={14} /> Smart Agricultural Intelligence</span>
        <h1 className="section-title">{hi ? 'स्मार्ट मौसम, सलाह और मिट्टी केंद्र' : 'Smart Weather, Advisory & Soil Hub'}</h1>
      </div>

      <div className="tabs" style={{ maxWidth: 620, margin: '0 auto 24px' }}>
        <button type="button" className={`tab-btn${tab === 'weather' ? ' active' : ''}`} onClick={() => setTab('weather')}>
          {hi ? '5-दिन मौसम' : '5-Day Weather'}
        </button>
        <button type="button" className={`tab-btn${tab === 'advisory' ? ' active' : ''}`} onClick={() => setTab('advisory')}>
          {hi ? 'स्मार्ट फसल सलाह' : 'Crop Advisory'}
        </button>
        <button type="button" className={`tab-btn${tab === 'soil' ? ' active' : ''}`} onClick={() => setTab('soil')}>
          {hi ? 'मिट्टी स्वास्थ्य' : 'Soil Health'}
        </button>
      </div>

      {/* WEATHER TAB */}
      {tab === 'weather' && (
        <div className="card">
          <form onSubmit={(e) => { e.preventDefault(); fetchForecast({ loc: wLocation }); }} style={{ display: 'flex', flexWrap: 'wrap', gap: 10, marginBottom: 18 }}>
            <input className="input" style={{ flex: '1 1 240px' }} placeholder={hi ? 'जिला / शहर लिखें (जैसे: Greater Noida)' : 'Enter district / city (e.g., Nashik)'} value={wLocation} onChange={(e) => setWLocation(e.target.value)} />
            <button type="submit" className="btn btn-primary" disabled={wLoading || !wLocation.trim()}>
              <CloudRain size={17} /> {hi ? 'पूर्वानुमान देखें' : 'Get Forecast'}
            </button>
            <button type="button" className="btn btn-outline" onClick={handleUseGps}>
              <Compass size={17} /> {hi ? 'मेरी लोकेशन' : 'Use GPS'}
            </button>
          </form>

          {wError && <div className="alert alert-danger" style={{ marginBottom: 14 }}>{wError}</div>}

          {forecast && (
            <>
              <div style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'space-between', alignItems: 'center', marginBottom: 14, gap: 8 }}>
                <div>
                  <strong style={{ fontSize: '1.15rem', color: 'var(--color-primary)' }}>
                    <MapPin size={15} style={{ display: 'inline', verticalAlign: 'middle' }} /> {forecast.location?.name}{forecast.location?.state ? `, ${forecast.location.state}` : ''}
                  </strong>
                  <div style={{ fontSize: '0.82rem', color: 'var(--color-text-muted)' }}>{forecast.source}</div>
                </div>
                <span className="badge badge-info">{forecast.current?.description}</span>
              </div>

              <div className="grid-4" style={{ marginBottom: 16 }}>
                <div style={{ background: 'var(--color-surface-alt)', padding: 12, borderRadius: 12 }}>
                  <small>{hi ? 'तापमान' : 'Temp'}</small>
                  <div style={{ fontSize: '1.35rem', fontWeight: 800 }}>{forecast.current?.temperature}°C</div>
                </div>
                <div style={{ background: 'var(--color-surface-alt)', padding: 12, borderRadius: 12 }}>
                  <small><Droplets size={13} /> {hi ? 'नमी' : 'Humidity'}</small>
                  <div style={{ fontSize: '1.35rem', fontWeight: 800 }}>{forecast.current?.humidity}%</div>
                </div>
                <div style={{ background: 'var(--color-surface-alt)', padding: 12, borderRadius: 12 }}>
                  <small><CloudRain size={13} /> {hi ? 'वर्षा' : 'Rain'}</small>
                  <div style={{ fontSize: '1.35rem', fontWeight: 800 }}>{forecast.current?.rain} mm</div>
                </div>
                <div style={{ background: 'var(--color-surface-alt)', padding: 12, borderRadius: 12 }}>
                  <small><Wind size={13} /> {hi ? 'हवा' : 'Wind'}</small>
                  <div style={{ fontSize: '1.35rem', fontWeight: 800 }}>{forecast.current?.wind_speed} km/h</div>
                </div>
              </div>

              <div style={{ display: 'grid', gap: 10, marginBottom: 18 }}>
                {forecast.alerts?.map((a, i) => (
                  <div key={i} className={`alert ${a.severity === 'high' ? 'alert-danger' : a.severity === 'moderate' ? 'alert-warning' : 'alert-success'}`}>
                    <AlertTriangle size={18} style={{ flexShrink: 0 }} />
                    <div><strong>{a.title}</strong>: {a.advice}</div>
                  </div>
                ))}
              </div>

              <h3 style={{ margin: '0 0 12px', color: 'var(--color-primary)' }}>
                {hi ? '5 दिन का पूर्वानुमान' : '5-Day Forecast'}
              </h3>
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(150px, 1fr))', gap: 10 }}>
                {forecast.forecast?.map((d) => (
                  <div key={d.date} style={{ background: 'var(--color-bg)', border: '1px solid var(--color-border)', borderRadius: 14, padding: 12 }}>
                    <div style={{ fontWeight: 700, color: 'var(--color-primary)', fontSize: '0.88rem' }}>{d.date}</div>
                    <div style={{ fontSize: '0.82rem', color: 'var(--color-text-secondary)', margin: '4px 0' }}>{d.description}</div>
                    <div style={{ fontWeight: 800 }}>{d.temp_min}° / {d.temp_max}°C</div>
                    <div style={{ fontSize: '0.8rem', color: 'var(--color-info)' }}>🌧️ {d.rain_mm} mm ({d.rain_probability}%)</div>
                    <div style={{ fontSize: '0.78rem', color: 'var(--color-text-muted)' }}>💨 {d.wind_max_kmh} km/h</div>
                  </div>
                ))}
              </div>
            </>
          )}
        </div>
      )}

      {/* ADVISORY TAB */}
      {tab === 'advisory' && (
        <div className="card">
          <form onSubmit={handleAdvisory}>
            <div className="grid-3">
              <div className="field">
                <label>{hi ? 'फसल' : 'Crop'}</label>
                <input className="input" value={advForm.crop_type} onChange={(e) => setAdvForm({ ...advForm, crop_type: e.target.value })} />
              </div>
              <div className="field">
                <label>{hi ? 'मिट्टी का प्रकार' : 'Soil Type'}</label>
                <select className="select" value={advForm.soil_type} onChange={(e) => setAdvForm({ ...advForm, soil_type: e.target.value })}>
                  <option value="Loamy">Loamy (दोमट)</option>
                  <option value="Clay">Clay (चिकनी)</option>
                  <option value="Sandy">Sandy (बलुई)</option>
                  <option value="Black">Black (काली)</option>
                  <option value="Red">Red (लाल)</option>
                </select>
              </div>
              <div className="field">
                <label>{hi ? 'सीजन' : 'Season'}</label>
                <select className="select" value={advForm.season} onChange={(e) => setAdvForm({ ...advForm, season: e.target.value })}>
                  <option value="Rabi">Rabi (रबी)</option>
                  <option value="Kharif">Kharif (खरीफ)</option>
                  <option value="Zaid">Zaid (जायद)</option>
                </select>
              </div>
              <div className="field">
                <label>{hi ? 'जिला / शहर (लाइव मौसम हेतु)' : 'Location (for live weather)'}</label>
                <input className="input" placeholder="e.g., Lucknow" value={advForm.location} onChange={(e) => setAdvForm({ ...advForm, location: e.target.value })} />
              </div>
              <div className="field">
                <label>{hi ? 'वृद्धि अवस्था' : 'Growth Stage'}</label>
                <select className="select" value={advForm.growth_stage} onChange={(e) => setAdvForm({ ...advForm, growth_stage: e.target.value })}>
                  <option value="Sowing">Sowing (बुवाई)</option>
                  <option value="Vegetative">Vegetative (बढ़वार)</option>
                  <option value="Flowering">Flowering (फूल)</option>
                  <option value="Fruiting">Fruiting (फल)</option>
                </select>
              </div>
            </div>
            <div className="field">
              <label>{hi ? 'आपका कृषि प्रश्न *' : 'Your Farming Question *'}</label>
              <textarea className="textarea" required placeholder={hi ? 'जैसे: इस मौसम में सिंचाई और रोग बचाव कैसे करें?' : 'e.g., How should I irrigate and prevent blights this season?'} value={advForm.question} onChange={(e) => setAdvForm({ ...advForm, question: e.target.value })} />
            </div>
            <button type="submit" className="btn btn-primary" disabled={advLoading}>
              {advLoading ? (hi ? 'सलाह तैयार हो रही है...' : 'Generating...') : (hi ? 'स्मार्ट सलाह प्राप्त करें' : 'Get Smart Advisory')}
            </button>
          </form>

          {advResult && (
            <div style={{ marginTop: 22, display: 'grid', gap: 14 }}>
              <div className="alert alert-success" style={{ flexDirection: 'column' }}>
                <strong style={{ display: 'flex', alignItems: 'center', gap: 6 }}>
                  <ShieldCheck size={18} /> {hi ? 'सत्यापित कृषि मार्गदर्शन' : 'Verified Agricultural Guidance'}
                </strong>
                <ul style={{ margin: '6px 0 0', paddingLeft: 18, display: 'grid', gap: 6 }}>
                  {advResult.verified_guidance?.map((p, i) => <li key={i}>{p}</li>)}
                </ul>
              </div>
              <div className="alert alert-info" style={{ flexDirection: 'column' }}>
                <strong style={{ display: 'flex', alignItems: 'center', gap: 6 }}>
                  <Sparkles size={18} /> {hi ? 'AI सुझाव' : 'AI-Generated Suggestion'} ({advResult.ai_engine})
                </strong>
                <div style={{ whiteSpace: 'pre-wrap', marginTop: 6 }}>{advResult.ai_suggestion}</div>
              </div>
            </div>
          )}
        </div>
      )}

      {/* SOIL HEALTH TAB */}
      {tab === 'soil' && (
        <div className="card">
          <div className="alert alert-warning" style={{ marginBottom: 16 }}>
            <FlaskConical size={18} style={{ flexShrink: 0 }} />
            <span>
              {hi
                ? 'महत्वपूर्ण: मिट्टी की जांच साधारण फोटो से नहीं की जा सकती। कृपया अपनी Soil Health Card या प्रयोगशाला रिपोर्ट के वास्तविक मान दर्ज करें।'
                : 'Important: Soil properties cannot be measured from an ordinary photograph. Enter actual measurements from your Soil Health Card or lab test.'}
            </span>
          </div>

          <form onSubmit={handleSoil}>
            <div className="grid-3">
              <div className="field">
                <label>{hi ? 'मिट्टी का प्रकार' : 'Soil Type'}</label>
                <select className="select" value={soilForm.soil_type} onChange={(e) => setSoilForm({ ...soilForm, soil_type: e.target.value })}>
                  <option value="Loamy">Loamy (दोमट)</option>
                  <option value="Clay">Clay (चिकनी)</option>
                  <option value="Sandy">Sandy (बलुई)</option>
                  <option value="Alluvial">Alluvial (जलोढ़)</option>
                  <option value="Black">Black (काली)</option>
                </select>
              </div>
              <div className="field">
                <label>Soil pH (0–14) *</label>
                <input className="input" type="number" step="0.1" min="0" max="14" required value={soilForm.ph} onChange={(e) => setSoilForm({ ...soilForm, ph: e.target.value })} />
              </div>
              <div className="field">
                <label>Nitrogen (kg/ha)</label>
                <input className="input" type="number" step="1" min="0" value={soilForm.nitrogen} onChange={(e) => setSoilForm({ ...soilForm, nitrogen: e.target.value })} />
              </div>
              <div className="field">
                <label>Phosphorus (kg/ha)</label>
                <input className="input" type="number" step="0.5" min="0" value={soilForm.phosphorus} onChange={(e) => setSoilForm({ ...soilForm, phosphorus: e.target.value })} />
              </div>
              <div className="field">
                <label>Potassium (kg/ha)</label>
                <input className="input" type="number" step="1" min="0" value={soilForm.potassium} onChange={(e) => setSoilForm({ ...soilForm, potassium: e.target.value })} />
              </div>
              <div className="field">
                <label>Organic Carbon (%)</label>
                <input className="input" type="number" step="0.05" min="0" max="20" value={soilForm.organic_carbon} onChange={(e) => setSoilForm({ ...soilForm, organic_carbon: e.target.value })} />
              </div>
            </div>
            <button type="submit" className="btn btn-primary" disabled={soilLoading}>
              {hi ? 'मिट्टी रिपोर्ट का विश्लेषण करें' : 'Analyze Soil Measurements'}
            </button>
          </form>

          {soilResult && (
            <div style={{ marginTop: 22, padding: 18, borderRadius: 16, background: 'var(--color-bg)', border: '1px solid var(--color-border)' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12, flexWrap: 'wrap', gap: 8 }}>
                <strong style={{ fontSize: '1.15rem', color: 'var(--color-primary)' }}>
                  {hi ? 'मिट्टी स्वास्थ्य स्कोर' : 'Soil Health Score'}: {soilResult.health_score}/100
                </strong>
                <span className={`badge ${soilResult.health_score >= 80 ? 'badge-healthy' : soilResult.health_score >= 55 ? 'badge-warning' : 'badge-diseased'}`}>
                  {soilResult.analysis?.rating}
                </span>
              </div>
              <div className="grid-3" style={{ gap: 10, marginBottom: 14 }}>
                {soilResult.analysis?.metrics?.map((m) => (
                  <div key={m.name} style={{ background: '#fff', padding: 10, borderRadius: 10, border: '1px solid var(--color-border)' }}>
                    <div style={{ fontSize: '0.78rem', color: 'var(--color-text-muted)' }}>{m.name}</div>
                    <strong>{m.value}</strong> — <span className={`badge ${m.status === 'optimal' ? 'badge-healthy' : m.status === 'moderate' ? 'badge-warning' : 'badge-diseased'}`}>{m.label}</span>
                  </div>
                ))}
              </div>
              <ul style={{ margin: 0, paddingLeft: 18, display: 'grid', gap: 6 }}>
                {soilResult.analysis?.recommendations?.map((r, i) => <li key={i}>{r}</li>)}
              </ul>
            </div>
          )}

          {soilHistory.length > 0 && (
            <div style={{ marginTop: 20 }}>
              <h3 style={{ color: 'var(--color-primary)', margin: '0 0 10px' }}>
                {hi ? 'पिछली मिट्टी रिपोर्ट' : 'Saved Soil Reports'}
              </h3>
              <div style={{ display: 'grid', gap: 8 }}>
                {soilHistory.slice(0, 5).map((r) => (
                  <div key={r.id} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: 10, background: 'var(--color-surface-alt)', borderRadius: 10, fontSize: '0.88rem' }}>
                    <span><strong>{r.soil_type}</strong> • pH {r.ph} • Score {r.health_score}/100</span>
                    <small style={{ color: 'var(--color-text-muted)' }}>{String(r.created_at || '').slice(0, 10)}</small>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
