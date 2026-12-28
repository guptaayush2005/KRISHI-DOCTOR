import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { AlertTriangle, Camera, FlaskConical, Search, ShieldAlert } from 'lucide-react';
import { api } from '../services/api';
import { useLanguage } from '../context/LanguageContext';

export default function NutrientsPage() {
  const { language } = useLanguage();
  const hi = language !== 'en';
  const [data, setData] = useState(null);
  const [group, setGroup] = useState('');
  const [search, setSearch] = useState('');
  const [file, setFile] = useState(null);
  const [scanRes, setScanRes] = useState(null);
  const [scanning, setScanning] = useState(false);
  const [error, setError] = useState('');

  const load = (g = group, q = search) => {
    api.nutrientCatalog({ groupType: g, search: q }).then(setData).catch((e) => setError(e.message));
  };

  useEffect(() => {
    load('', '');
  }, []);

  const handleScan = async () => {
    if (!file) return;
    setScanning(true);
    setError('');
    setScanRes(null);
    try {
      const fd = new FormData();
      fd.append('file', file);
      setScanRes(await api.scanNutrient(fd));
    } catch (e) {
      setError(e.message || 'Scan failed');
    } finally {
      setScanning(false);
    }
  };

  const nutrients = data?.nutrients || [];

  return (
    <div className="container section">
      <div className="section-header" style={{ marginBottom: 20 }}>
        <span className="section-eyebrow">
          <FlaskConical size={14} /> {hi ? 'पोषक तत्व कमी जांच (Wave 4)' : 'Wave 4 • Nutrient Deficiency Hub'}
        </span>
        <h1 className="section-title">
          {hi ? '11 पौध पोषक तत्वों की कमी मार्गदर्शिका' : 'Plant Nutrient Deficiency Guide & Scanner'}
        </h1>
        <p className="section-subtitle">
          {data?.disclaimer || (hi ? 'मिट्टी परीक्षण के बिना केवल फोटो से पक्का NPK निर्णय न लें।' : 'Always confirm nutrient deficiencies via Soil Health Card lab testing.')}
        </p>
      </div>

      {/* HONEST SCANNER */}
      <div className="card" style={{ marginBottom: 20 }}>
        <h2 style={{ margin: '0 0 10px', fontSize: '1.06rem', color: 'var(--color-primary)' }}>
          {data?.model_ready
            ? (hi ? 'पोषक तत्व फोटो स्कैनर (8 LIVE • N, P, K, Ca, Mg, Fe, B, Mn | S, Zn, Cu: SOON)' : 'Nutrient Deficiency Pre-Scanner (8 LIVE • S, Zn, Cu: COMING SOON)')
            : (hi ? 'पोषक तत्व फोटो प्री-चेक (मॉडल Status: COMING SOON)' : 'Leaf Pre-Check (Nutrient Vision Model: COMING SOON)')}
        </h2>
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: 10, alignItems: 'center' }}>
          <input type="file" accept="image/jpeg,image/png,image/webp" className="input" style={{ flex: 1, minWidth: 200 }} onChange={(e) => setFile(e.target.files?.[0] || null)} />
          <button type="button" className="btn btn-primary" disabled={!file || scanning} onClick={handleScan}>
            <Camera size={16} /> <span>{scanning ? (hi ? 'जांच रहे हैं...' : 'Checking...') : (hi ? 'चेक करें' : 'Check Photo')}</span>
          </button>
          <Link to="/advisory" className="btn btn-outline">
            {hi ? 'मृदा स्वास्थ्य कार्ड (NPK)' : 'Soil Health Tool'}
          </Link>
        </div>
        {scanRes && (
          <div className={`alert ${scanRes.status === 'not_plant' ? 'alert-danger' : (scanRes.status === 'detected_deficiency' || scanRes.status === 'healthy') ? 'alert-info' : 'alert-warning'}`} style={{ marginTop: 12 }}>
            {scanRes.status === 'not_plant' ? <ShieldAlert size={18} /> : <AlertTriangle size={18} />}
            <div>
              <strong>
                {scanRes.status === 'not_plant'
                  ? (hi ? 'गलत फोटो (Wrong Photo)' : 'Wrong Photo')
                  : scanRes.status === 'healthy'
                  ? (hi ? `स्वस्थ पत्ती (${scanRes.confidence_pct}%)` : `Healthy Leaf (${scanRes.confidence_pct}%)`)
                  : scanRes.status === 'detected_deficiency'
                  ? (hi ? `संभावित कमी: ${scanRes.nutrient?.name_hi || scanRes.predicted_nutrient_key} (${scanRes.confidence_pct}%)` : `Possible Deficiency: ${scanRes.nutrient?.name_en || scanRes.predicted_nutrient_key} (${scanRes.confidence_pct}%)`)
                  : (hi ? `कम विश्वास (${scanRes.confidence_pct}%)` : `Low Confidence (${scanRes.confidence_pct}%)`)}
              </strong>
              <p style={{ margin: '4px 0 0', fontSize: '0.88rem' }}>{scanRes.notes}</p>
              {scanRes.top_predictions?.length > 1 && (
                <div style={{ marginTop: 6, fontSize: '0.82rem' }}>
                  <strong>{hi ? 'अन्य संभावनाएँ:' : 'Top Candidates:'}</strong>{' '}
                  {scanRes.top_predictions.map((c) => `${c.nutrient_key} (${c.confidence_pct}%)`).join(' • ')}
                </div>
              )}
            </div>
          </div>
        )}
      </div>

      {/* FILTERS */}
      <form className="card" style={{ marginBottom: 18 }} onSubmit={(e) => { e.preventDefault(); load(group, search); }}>
        <div className="grid-3" style={{ gap: 12, alignItems: 'end' }}>
          <div className="field" style={{ marginBottom: 0 }}>
            <label htmlFor="nut-search">{hi ? 'पोषक तत्व या फसल खोजें' : 'Search Nutrient / Symbol / Crop'}</label>
            <input id="nut-search" className="input" placeholder="N, P, K, Iron, Zinc, Rice..." value={search} onChange={(e) => setSearch(e.target.value)} />
          </div>
          <div className="field" style={{ marginBottom: 0 }}>
            <label htmlFor="nut-grp">{hi ? 'समूह' : 'Group'}</label>
            <select id="nut-grp" className="select" value={group} onChange={(e) => { setGroup(e.target.value); load(e.target.value, search); }}>
              <option value="">{hi ? 'सभी (11)' : 'All (11)'}</option>
              <option value="primary_macro">Primary Macro (N, P, K)</option>
              <option value="secondary_macro">Secondary Macro (Ca, Mg, S)</option>
              <option value="micro">Micronutrients (Fe, Zn, B, Mn, Cu)</option>
            </select>
          </div>
          <button type="submit" className="btn btn-primary">
            <Search size={16} /> <span>{hi ? 'फ़िल्टर करें' : 'Filter'}</span>
          </button>
        </div>
      </form>

      {error && <div className="alert alert-danger" style={{ marginBottom: 16 }}>{error}</div>}

      <div className="grid-2">
        {nutrients.map((n) => (
          <article key={n.nutrient_key} className="card" style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', gap: 8 }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
                <span style={{ width: 38, height: 38, borderRadius: 10, background: 'var(--color-primary-soft)', color: 'var(--color-primary)', display: 'grid', placeItems: 'center', fontWeight: 800, flexShrink: 0 }}>
                  {n.symbol}
                </span>
                <div>
                  <h2 style={{ margin: 0, fontSize: '1.02rem', color: 'var(--color-primary)' }}>{hi ? n.name_hi : n.name_en}</h2>
                  <small style={{ color: 'var(--color-text-muted)' }}>{hi ? n.name_en : n.name_hi} • {n.mobility}</small>
                </div>
              </div>
              <span className={`badge ${n.support_status === 'trained' ? 'badge-success' : 'badge-neutral'}`} style={{ flexShrink: 0 }}>
                {n.support_status === 'trained' ? 'LIVE' : 'SOON'}
              </span>
            </div>
            <p style={{ margin: 0, fontSize: '0.88rem', color: 'var(--color-text-secondary)' }}>
              {hi ? n.symptoms_hi : n.symptoms_en}
            </p>
            <div style={{ fontSize: '0.82rem' }}><strong>{hi ? 'कारण:' : 'Causes:'}</strong> {n.causes_en}</div>
            <ul style={{ margin: 0, paddingLeft: 18, fontSize: '0.82rem', color: 'var(--color-text-secondary)' }}>
              {n.prevention.map((tip, i) => <li key={i}>{tip}</li>)}
            </ul>
            <small style={{ color: 'var(--color-text-muted)', marginTop: 'auto' }}>{n.reference_source}</small>
          </article>
        ))}
      </div>
    </div>
  );
}
