import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Bug, Camera, Search } from 'lucide-react';
import { api } from '../services/api';
import { useLanguage } from '../context/LanguageContext';

export default function PestLibraryPage() {
  const { language } = useLanguage();
  const hi = language !== 'en';
  const [data, setData] = useState(null);
  const [search, setSearch] = useState('');
  const [status, setStatus] = useState('');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const load = (st = status, q = search) => {
    setLoading(true);
    api
      .pestCatalog({ status: st, search: q })
      .then(setData)
      .catch((err) => setError(err.message || 'Could not load pest library.'))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    load('', '');
  }, []);

  const counts = data?.counts || { total: 0, trained: 0, in_testing: 0, coming_soon: 0 };
  const pests = data?.pests || [];

  return (
    <div className="container section">
      <div className="section-header" style={{ marginBottom: 20 }}>
        <span className="section-eyebrow">
          <Bug size={14} /> {hi ? 'कीट जानकारी व फसल-कीट संबंध' : 'Pest Information & Crop-Pest Directory'}
        </span>
        <h1 className="section-title">{hi ? 'कृषि कीट पुस्तकालय' : 'Agricultural Pest Library'}</h1>
        <p className="section-subtitle">
          {hi
            ? `अभी ${counts.trained} कीट-नुकसान वर्ग (Tomato Spider Mite) TRAINED है, और ${counts.coming_soon} कीट प्रजातियाँ COMING SOON हैं।`
            : `${counts.trained} pest-damage class is TRAINED (Tomato Spider Mite); ${counts.coming_soon} pest species are documented as COMING SOON with verified IPM prevention.`}
        </p>
      </div>

      <form className="card" style={{ marginBottom: 18 }} onSubmit={(e) => { e.preventDefault(); load(status, search); }}>
        <div className="grid-4" style={{ gap: 12, alignItems: 'end' }}>
          <div className="field" style={{ marginBottom: 0 }}>
            <label htmlFor="pest-search">{hi ? 'कीट या फसल खोजें' : 'Search Pest or Crop'}</label>
            <input id="pest-search" className="input" placeholder={hi ? 'जैसे: माहू, cotton, Fall Armyworm...' : 'e.g., Aphids, cotton, rice...'} value={search} onChange={(e) => setSearch(e.target.value)} />
          </div>
          <div className="field" style={{ marginBottom: 0 }}>
            <label htmlFor="pest-status">{hi ? 'स्थिति' : 'Status'}</label>
            <select id="pest-status" className="select" value={status} onChange={(e) => { setStatus(e.target.value); load(e.target.value, search); }}>
              <option value="">{hi ? 'सभी' : 'All'} ({counts.total})</option>
              <option value="trained">TRAINED ({counts.trained})</option>
              <option value="coming_soon">COMING SOON ({counts.coming_soon})</option>
            </select>
          </div>
          <button type="submit" className="btn btn-primary">
            <Search size={16} /> <span>{hi ? 'खोजें' : 'Search'}</span>
          </button>
          <Link to="/pests" className="btn btn-outline">
            <Camera size={16} /> <span>{hi ? 'कीट स्कैनर' : 'Pest Scanner'}</span>
          </Link>
        </div>
      </form>

      {error && <div className="alert alert-danger" style={{ marginBottom: 16 }}>{error}</div>}
      {loading && <div className="skeleton" style={{ height: 240 }} />}

      {!loading && (
        <div className="grid-2">
          {pests.map((p) => (
            <article key={p.pest_key} className="card" style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', gap: 8 }}>
                <div>
                  <h2 style={{ margin: 0, fontSize: '1.05rem', color: 'var(--color-primary)' }}>
                    {hi ? p.name_hi : p.name_en}
                  </h2>
                  <small style={{ color: 'var(--color-text-muted)', fontStyle: 'italic' }}>
                    {hi ? p.name_en : p.name_hi} • {p.scientific_name}
                  </small>
                </div>
                <span className={`badge ${p.support_status === 'trained' ? 'badge-healthy' : 'badge-neutral'}`} style={{ flexShrink: 0 }}>
                  {p.support_status === 'trained' ? 'TRAINED' : 'SOON'}
                </span>
              </div>

              <div style={{ display: 'flex', gap: 6, flexWrap: 'wrap' }}>
                <span className="badge badge-info">{p.detection_mode.replace('_', ' ')}</span>
                <span className="badge badge-neutral">{p.pest_group}</span>
              </div>

              <p style={{ margin: 0, fontSize: '0.88rem', color: 'var(--color-text-secondary)' }}>
                {hi ? p.symptoms_hi : p.symptoms_en}
              </p>

              <div style={{ fontSize: '0.82rem' }}>
                <strong>{hi ? 'प्रभावित फसलें:' : 'Affected Crops:'}</strong> {p.affected_crops.join(', ')}
              </div>

              {p.prevention?.length > 0 && (
                <ul style={{ margin: 0, paddingLeft: 18, fontSize: '0.82rem', color: 'var(--color-text-secondary)' }}>
                  {p.prevention.slice(0, 3).map((tip, i) => <li key={i}>{tip}</li>)}
                </ul>
              )}
              <small style={{ color: 'var(--color-text-muted)', marginTop: 'auto' }}>
                {hi ? 'स्रोत:' : 'Source:'} {p.reference_source}
              </small>
            </article>
          ))}
        </div>
      )}
    </div>
  );
}
