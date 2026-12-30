import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { AlertCircle, Camera, CheckCircle2, Globe2, Search, ShieldCheck, Sprout } from 'lucide-react';
import { api } from '../services/api';
import { useLanguage } from '../context/LanguageContext';

export default function GlobalCropsPage() {
  const { language } = useLanguage();
  const hi = language !== 'en';

  const [data, setData] = useState(null);
  const [category, setCategory] = useState('');
  const [status, setStatus] = useState('');
  const [search, setSearch] = useState('');
  const [selectedCrop, setSelectedCrop] = useState(null);
  const [registryDetail, setRegistryDetail] = useState(null);
  const [diseases, setDiseases] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const loadCrops = async (cat = category, st = status, q = search) => {
    setLoading(true);
    setError('');
    try {
      const res = await api.globalCrops({ category: cat, status: st, search: q });
      setData(res);
    } catch (err) {
      setError(err.message || 'Failed to load crop directory.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadCrops('', '', '');
  }, []);

  const handleOpenCrop = async (crop) => {
    setSelectedCrop(crop);
    setRegistryDetail(null);
    setDiseases([]);
    try {
      const [res, reg] = await Promise.all([
        api.cropDiseases(crop.crop_key).catch(() => ({ diseases: [] })),
        api.cropRegistryDetail(crop.crop_key).catch(() => null),
      ]);
      setDiseases(res.diseases || []);
      setRegistryDetail(reg);
    } catch {
      setDiseases([]);
    }
  };

  const counts = data?.counts || { total: 0, trained: 0, in_testing: 0, coming_soon: 0 };
  const categories = data?.categories || [];
  const crops = data?.crops || [];

  return (
    <div className="container section">
      <div className="section-header" style={{ marginBottom: 22 }}>
        <span className="section-eyebrow">
          <Globe2 size={14} /> {hi ? 'वैश्विक फसल निर्देशिका' : 'Global Crop Directory'}
        </span>
        <h1 className="section-title">
          {hi ? 'समर्थित और आगामी फसलें' : 'Supported & Planned Crop Coverage'}
        </h1>
        <p className="section-subtitle">
          {hi
            ? `अभी ${counts.trained} फसलें AI जांच के लिए TRAINED हैं। बाकी ${counts.coming_soon} फसलें आने वाले मॉडल अपडेट्स के लिए योजनाबद्ध हैं।`
            : `Currently ${counts.trained} crops are TRAINED for live AI disease screening. ${counts.coming_soon} additional global crops are cataloged as COMING SOON.`}
        </p>
      </div>

      {/* COUNTERS */}
      <div className="grid-3" style={{ marginBottom: 18 }}>
        <button type="button" className="card" style={{ textAlign: 'left', cursor: 'pointer', borderColor: status === 'trained' ? 'var(--color-primary)' : '#bbf7d0', background: '#f0fdf4' }} onClick={() => { const next = status === 'trained' ? '' : 'trained'; setStatus(next); loadCrops(category, next, search); }}>
          <div style={{ fontSize: '0.78rem', fontWeight: 700, color: '#166534' }}>TRAINED (Live AI)</div>
          <div style={{ fontSize: '1.8rem', fontWeight: 800, color: 'var(--color-primary)' }}>{counts.trained}</div>
        </button>
        <button type="button" className="card" style={{ textAlign: 'left', cursor: 'pointer', borderColor: status === 'in_testing' ? 'var(--color-primary)' : '#fde68a', background: '#fffbeb' }} onClick={() => { const next = status === 'in_testing' ? '' : 'in_testing'; setStatus(next); loadCrops(category, next, search); }}>
          <div style={{ fontSize: '0.78rem', fontWeight: 700, color: '#92400e' }}>IN TESTING</div>
          <div style={{ fontSize: '1.8rem', fontWeight: 800, color: '#b45309' }}>{counts.in_testing}</div>
        </button>
        <button type="button" className="card" style={{ textAlign: 'left', cursor: 'pointer', borderColor: status === 'coming_soon' ? 'var(--color-primary)' : 'var(--color-border)' }} onClick={() => { const next = status === 'coming_soon' ? '' : 'coming_soon'; setStatus(next); loadCrops(category, next, search); }}>
          <div style={{ fontSize: '0.78rem', fontWeight: 700, color: 'var(--color-text-muted)' }}>COMING SOON</div>
          <div style={{ fontSize: '1.8rem', fontWeight: 800, color: 'var(--color-text)' }}>{counts.coming_soon}</div>
        </button>
      </div>

      {/* FILTERS */}
      <form
        className="card"
        style={{ marginBottom: 20 }}
        onSubmit={(e) => {
          e.preventDefault();
          loadCrops(category, status, search);
        }}
      >
        <div className="grid-4" style={{ gap: 12, alignItems: 'end' }}>
          <div className="field" style={{ marginBottom: 0 }}>
            <label htmlFor="crop-search">{hi ? 'फसल खोजें' : 'Search Crop'}</label>
            <input id="crop-search" className="input" placeholder={hi ? 'जैसे: गेहूँ, धान, आम, Tomato...' : 'e.g., Wheat, Rice, Mango, Tomato...'} value={search} onChange={(e) => setSearch(e.target.value)} />
          </div>
          <div className="field" style={{ marginBottom: 0 }}>
            <label htmlFor="crop-cat">{hi ? 'श्रेणी' : 'Category'}</label>
            <select id="crop-cat" className="select" value={category} onChange={(e) => { setCategory(e.target.value); loadCrops(e.target.value, status, search); }}>
              <option value="">{hi ? 'सभी श्रेणियाँ' : 'All Categories'}</option>
              {categories.map((c) => (
                <option key={c.key} value={c.key}>{hi ? `${c.hi} (${c.en})` : c.en}</option>
              ))}
            </select>
          </div>
          <button type="submit" className="btn btn-primary">
            <Search size={16} />
            <span>{hi ? 'खोजें' : 'Filter'}</span>
          </button>
          <Link to="/transparency" className="btn btn-outline">
            <ShieldCheck size={16} />
            <span>{hi ? 'मॉडल पारदर्शिता' : 'Transparency'}</span>
          </Link>
        </div>
      </form>

      {error && <div className="alert alert-danger" style={{ marginBottom: 16 }}>{error}</div>}

      {/* SELECTED CROP DETAIL */}
      {selectedCrop && (
        <div className="card" style={{ marginBottom: 20, borderColor: selectedCrop.support_status === 'trained' ? '#22c55e' : 'var(--color-warning-border)' }}>
          <div style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'space-between', alignItems: 'center', gap: 10, marginBottom: 10 }}>
            <div>
              <h2 style={{ margin: 0, color: 'var(--color-primary)' }}>
                {hi ? selectedCrop.name_hi : selectedCrop.name_en} ({hi ? selectedCrop.name_en : selectedCrop.name_hi})
              </h2>
              <small style={{ color: 'var(--color-text-muted)', fontStyle: 'italic' }}>{selectedCrop.scientific_name}</small>
            </div>
            <div style={{ display: 'flex', gap: 8, alignItems: 'center', flexWrap: 'wrap' }}>
              <span className={`badge ${selectedCrop.support_status === 'trained' ? 'badge-healthy' : 'badge-neutral'}`}>
                {selectedCrop.support_status.toUpperCase().replace('_', ' ')}
              </span>
              <button type="button" className="btn btn-ghost btn-sm" onClick={() => setSelectedCrop(null)}>
                {hi ? 'बंद करें' : 'Close'}
              </button>
            </div>
          </div>

          {registryDetail?.capabilities && (
            <div className="grid-4" style={{ gap: 8, marginBottom: 12 }}>
              <div style={{ padding: '8px 10px', borderRadius: 10, background: 'var(--color-primary-soft)', fontSize: '0.76rem' }}>
                <div style={{ color: 'var(--color-text-muted)' }}>{hi ? 'सलाह / RAG' : 'Advisory'}</div>
                <strong style={{ color: 'var(--color-primary)' }}>{registryDetail.capabilities.advisory_status}</strong>
              </div>
              <div style={{ padding: '8px 10px', borderRadius: 10, background: registryDetail.capabilities.disease_ai_status === 'PARTIALLY SUPPORTED' ? '#dcfce7' : '#fef9c3', fontSize: '0.76rem' }}>
                <div style={{ color: 'var(--color-text-muted)' }}>{hi ? 'रोग AI फोटो' : 'Disease AI'}</div>
                <strong>{registryDetail.capabilities.disease_ai_status}</strong>
              </div>
              <div style={{ padding: '8px 10px', borderRadius: 10, background: '#fef9c3', fontSize: '0.76rem' }}>
                <div style={{ color: 'var(--color-text-muted)' }}>{hi ? 'कीट AI फोटो' : 'Pest AI'}</div>
                <strong>{registryDetail.capabilities.pest_ai_status}</strong>
              </div>
              <div style={{ padding: '8px 10px', borderRadius: 10, background: '#fef9c3', fontSize: '0.76rem' }}>
                <div style={{ color: 'var(--color-text-muted)' }}>{hi ? 'पोषक तत्व AI' : 'Nutrient AI'}</div>
                <strong>{registryDetail.capabilities.nutrient_ai_status}</strong>
              </div>
            </div>
          )}

          {selectedCrop.support_status === 'trained' && registryDetail?.capabilities?.disease_ai_status === 'PARTIALLY SUPPORTED' ? (
            <div className="alert alert-info" style={{ marginBottom: 12 }}>
              <CheckCircle2 size={18} style={{ flexShrink: 0 }} />
              <div style={{ display: 'flex', flexWrap: 'wrap', alignItems: 'center', justifyContent: 'space-between', gap: 10, width: '100%' }}>
                <span>
                  {(() => {
                    const dm = registryDetail.disease_model || {};
                    const ver = dm.model_version || 'ONNX';
                    const valTxt = dm.val_accuracy_pct != null ? `${dm.val_accuracy_pct}%` : '—';
                    const fieldTxtHi = dm.field_test_accuracy_pct != null
                      ? `Field PlantDoc: ${dm.field_test_accuracy_pct}%`
                      : 'बाहरी फ़ील्ड टेस्ट शेष';
                    const fieldTxtEn = dm.field_test_accuracy_pct != null
                      ? `Field PlantDoc: ${dm.field_test_accuracy_pct}%`
                      : 'External field_test pending';
                    return hi
                      ? `इस फसल के लिए ${dm.disease_classes_count} रोग वर्ग${dm.has_healthy_class ? ' + स्वस्थ पत्ती' : ''} लाइव हैं (${ver} • Val: ${valTxt} • ${fieldTxtHi})।`
                      : `${dm.disease_classes_count} disease class(es)${dm.has_healthy_class ? ' + healthy leaf' : ''} live (${ver} • Val: ${valTxt} • ${fieldTxtEn}).`;
                  })()}
                </span>
                <Link
                  to={String(registryDetail.disease_model?.model_version || '').startsWith('wave6') ? '/unified-scan' : '/scan'}
                  className="btn btn-primary btn-sm"
                >
                  <Camera size={14} /> <span>{hi ? 'अभी स्कैन करें' : 'Scan Leaf Now'}</span>
                </Link>
              </div>
            </div>
          ) : (
            <div className="alert alert-warning" style={{ marginBottom: 12 }}>
              <AlertCircle size={18} style={{ flexShrink: 0 }} />
              <div style={{ display: 'flex', flexDirection: 'column', gap: 8, width: '100%' }}>
                <span>
                  {registryDetail?.unsupported_message_hi && hi
                    ? registryDetail.unsupported_message_hi
                    : 'इस फसल के लिए अभी verified AI image diagnosis उपलब्ध नहीं है। आप इस फसल से संबंधित सवाल पूछ सकते हैं या कृषि विशेषज्ञ से सलाह ले सकते हैं।'}
                </span>
                <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8 }}>
                  <Link to="/assistant" state={{ prompt: hi ? `${selectedCrop.name_hi} फसल की देखभाल और संभावित रोगों के बारे में बताएं` : `Tell me about ${selectedCrop.name_en} crop management and common diseases` }} className="btn btn-primary btn-sm">
                    {hi ? 'AI डॉक्टर से पूछें' : 'Ask AI Assistant'}
                  </Link>
                  <Link to="/live-experts" className="btn btn-outline btn-sm">
                    {hi ? 'कृषि विशेषज्ञ से सलाह लें' : 'Consult Verified Expert'}
                  </Link>
                </div>
              </div>
            </div>
          )}

          {diseases.length > 0 && (
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8 }}>
              {diseases.map((d) => (
                <span key={d.class_key} className={`badge ${d.support_status === 'trained' ? 'badge-healthy' : 'badge-neutral'}`}>
                  {hi ? d.disease_name_hi : d.disease_name_en} ({d.pathogen_type})
                </span>
              ))}
            </div>
          )}
        </div>
      )}

      {/* CROP GRID */}
      {loading ? (
        <div className="skeleton" style={{ height: 220 }} />
      ) : (
        <div className="grid-3">
          {crops.map((crop) => (
            <article
              key={crop.crop_key}
              className="card card-hover"
              style={{ cursor: 'pointer', display: 'flex', flexDirection: 'column', gap: 6 }}
              onClick={() => handleOpenCrop(crop)}
            >
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', gap: 8 }}>
                <strong style={{ color: 'var(--color-primary)', fontSize: '1rem' }}>
                  <Sprout size={15} style={{ display: 'inline', verticalAlign: 'middle', marginRight: 4 }} />
                  {hi ? crop.name_hi : crop.name_en}
                </strong>
                <span className={`badge ${crop.support_status === 'trained' ? 'badge-healthy' : crop.support_status === 'in_testing' ? 'badge-warning' : 'badge-neutral'}`} style={{ flexShrink: 0 }}>
                  {crop.support_status === 'trained' ? 'TRAINED' : crop.support_status === 'in_testing' ? 'TESTING' : 'SOON'}
                </span>
              </div>
              <div style={{ fontSize: '0.84rem', color: 'var(--color-text-secondary)' }}>
                {hi ? crop.name_en : crop.name_hi} • {crop.category_label?.[hi ? 'hi' : 'en']}
              </div>
              {crop.scientific_name && (
                <div style={{ fontSize: '0.76rem', color: 'var(--color-text-muted)', fontStyle: 'italic' }}>
                  {crop.scientific_name}
                </div>
              )}
              {crop.support_status === 'trained' && (
                <div style={{ marginTop: 'auto', paddingTop: 6, fontSize: '0.8rem', fontWeight: 700, color: '#15803d' }}>
                  {crop.trained_classes_count} {hi ? 'प्रशिक्षित वर्ग • स्कैन के लिए तैयार' : 'trained classes • Ready to scan'}
                </div>
              )}
            </article>
          ))}
        </div>
      )}
    </div>
  );
}
