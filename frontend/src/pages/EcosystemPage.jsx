import { useEffect, useState } from 'react';
import { BookOpen, Bookmark, BookmarkCheck, Calculator, Calendar, ExternalLink, GraduationCap, Search, UserCheck } from 'lucide-react';
import { api, resolveMediaUrl } from '../services/api';
import { useLanguage } from '../context/LanguageContext';

export default function EcosystemPage() {
  const { language } = useLanguage();
  const hi = language !== 'en';
  const [tab, setTab] = useState('experts');

  // Experts & consultations
  const [experts, setExperts] = useState([]);
  const [consultations, setConsultations] = useState([]);
  const [cForm, setCForm] = useState({ crop_name: '', question: '', expert_id: '' });
  const [cFile, setCFile] = useState(null);
  const [cNotice, setCNotice] = useState('');

  // Knowledge library
  const [articles, setArticles] = useState([]);
  const [kSearch, setKSearch] = useState('');
  const [kCat, setKCat] = useState('');

  // Planning calculators
  const [calcForm, setCalcForm] = useState({ crop: 'tomato', area_acres: '1', soil_type: 'Loamy' });
  const [calcRes, setCalcRes] = useState(null);
  const [calendar, setCalendar] = useState([]);

  const loadExperts = () => {
    api.listExperts().then((r) => setExperts(r.experts || [])).catch(() => {});
    api.listConsultations().then((r) => setConsultations(r.consultations || [])).catch(() => {});
  };

  const loadKnowledge = () => {
    api.listKnowledge({ lang: language, category: kCat, search: kSearch }).then((r) => setArticles(r.articles || [])).catch(() => {});
  };

  useEffect(() => {
    loadExperts();
    api.cropCalendar(language).then((r) => setCalendar(r.calendar || [])).catch(() => {});
  }, [language]);

  useEffect(() => {
    loadKnowledge();
  }, [language, kCat, kSearch]);

  const handleConsult = async (e) => {
    e.preventDefault();
    setCNotice('');
    const fd = new FormData();
    fd.append('crop_name', cForm.crop_name);
    fd.append('question', cForm.question);
    if (cForm.expert_id) fd.append('expert_id', cForm.expert_id);
    if (cFile) fd.append('file', cFile);
    await api.submitConsultation(fd);
    setCForm({ crop_name: '', question: '', expert_id: '' });
    setCFile(null);
    setCNotice(hi ? 'आपका परामर्श अनुरोध सफलतापूर्वक दर्ज हो गया!' : 'Your consultation request has been submitted.');
    loadExperts();
  };

  const handleCalc = async (e) => {
    e.preventDefault();
    const res = await api.farmPlanCalc({
      crop: calcForm.crop,
      area_acres: Number(calcForm.area_acres),
      soil_type: calcForm.soil_type,
      language,
    });
    setCalcRes(res);
  };

  return (
    <div className="container section">
      <div className="section-header" style={{ marginBottom: 20 }}>
        <span className="section-eyebrow"><BookOpen size={14} /> Farmer Ecosystem</span>
        <h1 className="section-title">{hi ? 'कृषि विशेषज्ञ, ज्ञान भंडार और योजना कैलकुलेटर' : 'Experts, Knowledge Library & Farm Tools'}</h1>
      </div>

      <div className="tabs" style={{ maxWidth: 660, margin: '0 auto 24px' }}>
        <button type="button" className={`tab-btn${tab === 'experts' ? ' active' : ''}`} onClick={() => setTab('experts')}>
          {hi ? 'कृषि विशेषज्ञ' : 'Experts'}
        </button>
        <button type="button" className={`tab-btn${tab === 'library' ? ' active' : ''}`} onClick={() => setTab('library')}>
          {hi ? 'ज्ञान भंडार' : 'Knowledge Library'}
        </button>
        <button type="button" className={`tab-btn${tab === 'tools' ? ' active' : ''}`} onClick={() => setTab('tools')}>
          {hi ? 'कैलकुलेटर व कैलेंडर' : 'Calculators & Calendar'}
        </button>
      </div>

      {/* EXPERTS TAB */}
      {tab === 'experts' && (
        <div style={{ display: 'grid', gap: 20 }}>
          <div className="card">
            <h2 style={{ margin: '0 0 12px', color: 'var(--color-primary)', display: 'flex', alignItems: 'center', gap: 8 }}>
              <GraduationCap size={20} /> {hi ? 'सत्यापित कृषि विशेषज्ञ' : 'Verified Agricultural Experts'}
            </h2>
            {experts.length === 0 ? (
              <div className="alert alert-info">
                <UserCheck size={18} style={{ flexShrink: 0 }} />
                <span>
                  {hi
                    ? 'अभी कोई सत्यापित कृषि विशेषज्ञ ऑनबोर्ड नहीं है। हम नकली प्रोफाइल नहीं दिखाते — आप नीचे अपना प्रश्न भेज सकते हैं और विशेषज्ञ/एडमिन सत्यापन के बाद उत्तर प्राप्त करेंगे।'
                    : 'No verified agricultural experts are currently onboarded yet. We never show fake expert profiles — you can still submit your consultation request below for verified review.'}
                </span>
              </div>
            ) : (
              <div className="grid-3">
                {experts.map((ex) => (
                  <div key={ex.id} style={{ background: 'var(--color-bg)', padding: 14, borderRadius: 14, border: '1px solid var(--color-border)' }}>
                    <span className="badge badge-healthy" style={{ marginBottom: 6 }}>Verified</span>
                    <h3 style={{ margin: '4px 0', color: 'var(--color-primary)' }}>{ex.name}</h3>
                    <div style={{ fontSize: '0.84rem', fontWeight: 600 }}>{ex.qualification}</div>
                    <div style={{ fontSize: '0.82rem', color: 'var(--color-text-secondary)' }}>{ex.specialization}</div>
                    {ex.district && <small style={{ color: 'var(--color-text-muted)' }}>{ex.district}</small>}
                  </div>
                ))}
              </div>
            )}
          </div>

          <form onSubmit={handleConsult} className="card">
            <h2 style={{ margin: '0 0 14px', color: 'var(--color-primary)' }}>
              {hi ? 'विशेषज्ञ परामर्श अनुरोध भेजें' : 'Request Expert Consultation'}
            </h2>
            {cNotice && <div className="alert alert-success" style={{ marginBottom: 14 }}>{cNotice}</div>}
            <div className="grid-2">
              <div className="field">
                <label>{hi ? 'फसल का नाम *' : 'Crop Name *'}</label>
                <input className="input" required value={cForm.crop_name} onChange={(e) => setCForm({ ...cForm, crop_name: e.target.value })} />
              </div>
              <div className="field">
                <label>{hi ? 'पत्ती/फसल फोटो (वैकल्पिक)' : 'Crop Photo (optional)'}</label>
                <input type="file" accept="image/jpeg,image/png,image/webp" className="input" onChange={(e) => setCFile(e.target.files?.[0] || null)} />
              </div>
            </div>
            <div className="field">
              <label>{hi ? 'अपना प्रश्न लिखें *' : 'Describe your issue *'}</label>
              <textarea className="textarea" required value={cForm.question} onChange={(e) => setCForm({ ...cForm, question: e.target.value })} />
            </div>
            <button type="submit" className="btn btn-primary">{hi ? 'अनुरोध भेजें' : 'Submit Request'}</button>
          </form>

          {consultations.length > 0 && (
            <div className="card">
              <h2 style={{ margin: '0 0 12px', color: 'var(--color-primary)' }}>{hi ? 'मेरा परामर्श इतिहास' : 'My Consultation History'}</h2>
              <div style={{ display: 'grid', gap: 10 }}>
                {consultations.map((c) => (
                  <div key={c.id} style={{ background: 'var(--color-surface-alt)', padding: 12, borderRadius: 12 }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 6 }}>
                      <strong>{c.crop_name}</strong>
                      <span className={`badge ${c.status === 'answered' ? 'badge-healthy' : 'badge-warning'}`}>{c.status}</span>
                    </div>
                    <p style={{ margin: '0 0 8px', fontSize: '0.9rem' }}>{c.question}</p>
                    {c.image_url && <img src={resolveMediaUrl(c.image_url)} alt={c.crop_name} style={{ maxHeight: 160, borderRadius: 10, marginBottom: 8 }} />}
                    {c.expert_response && (
                      <div className="alert alert-success" style={{ padding: '8px 12px', fontSize: '0.88rem' }}>
                        <strong>{hi ? 'विशेषज्ञ उत्तर:' : 'Expert Response:'}</strong> {c.expert_response}
                      </div>
                    )}
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}

      {/* KNOWLEDGE LIBRARY TAB */}
      {tab === 'library' && (
        <div className="card">
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: 10, marginBottom: 16 }}>
            <div style={{ position: 'relative', flex: '1 1 240px' }}>
              <Search size={16} style={{ position: 'absolute', left: 12, top: '50%', transform: 'translateY(-50%)', color: 'var(--color-text-muted)' }} />
              <input className="input" style={{ paddingLeft: 36 }} placeholder={hi ? 'गाइड खोजें...' : 'Search guides...'} value={kSearch} onChange={(e) => setKSearch(e.target.value)} />
            </div>
            <select className="select" style={{ maxWidth: 200 }} value={kCat} onChange={(e) => setKCat(e.target.value)}>
              <option value="">{hi ? 'सभी श्रेणियां' : 'All Categories'}</option>
              <option value="diseases">Diseases</option>
              <option value="fertilizers">Fertilizers</option>
              <option value="irrigation">Irrigation</option>
              <option value="organic">Organic Farming</option>
              <option value="seasonal">Seasonal</option>
              <option value="harvesting">Harvesting</option>
            </select>
          </div>

          <div className="grid-2">
            {articles.map((a) => (
              <article key={a.id} style={{ background: 'var(--color-bg)', border: '1px solid var(--color-border)', borderRadius: 14, padding: 16, display: 'flex', flexDirection: 'column', gap: 8 }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <span className="badge badge-neutral">{a.category}</span>
                  <button type="button" className="btn btn-ghost btn-sm" onClick={() => api.toggleSaveArticle(a.id).then(loadKnowledge)}>
                    {a.is_saved ? <BookmarkCheck size={16} color="var(--color-primary)" /> : <Bookmark size={16} />}
                  </button>
                </div>
                <h3 style={{ margin: 0, color: 'var(--color-primary)', fontSize: '1.05rem' }}>{a.title}</h3>
                <p style={{ margin: 0, fontSize: '0.88rem', color: 'var(--color-text-secondary)' }}>{a.summary}</p>
                <p style={{ margin: 0, fontSize: '0.88rem' }}>{a.content}</p>
                {a.source_url && (
                  <a href={a.source_url} target="_blank" rel="noopener noreferrer" style={{ marginTop: 'auto', fontSize: '0.8rem', color: 'var(--color-primary)', fontWeight: 700, display: 'inline-flex', alignItems: 'center', gap: 4 }}>
                    {a.source_name || 'Official Reference'} <ExternalLink size={13} />
                  </a>
                )}
              </article>
            ))}
          </div>
        </div>
      )}

      {/* CALCULATORS & CROP CALENDAR TAB */}
      {tab === 'tools' && (
        <div style={{ display: 'grid', gap: 20 }}>
          <form onSubmit={handleCalc} className="card">
            <h2 style={{ margin: '0 0 14px', color: 'var(--color-primary)', display: 'flex', alignItems: 'center', gap: 8 }}>
              <Calculator size={20} /> {hi ? 'खाद, सिंचाई और पैदावार योजना कैलकुलेटर' : 'Fertilizer, Irrigation & Yield Planner'}
            </h2>
            <div className="grid-3">
              <div className="field">
                <label>{hi ? 'फसल' : 'Crop'}</label>
                <select className="select" value={calcForm.crop} onChange={(e) => setCalcForm({ ...calcForm, crop: e.target.value })}>
                  <option value="tomato">Tomato</option>
                  <option value="potato">Potato</option>
                  <option value="bell_pepper">Bell Pepper</option>
                  <option value="wheat">Wheat</option>
                  <option value="rice">Rice</option>
                </select>
              </div>
              <div className="field">
                <label>{hi ? 'भूमि क्षेत्रफल (एकड़)' : 'Area (Acres)'}</label>
                <input className="input" type="number" step="0.25" min="0.25" value={calcForm.area_acres} onChange={(e) => setCalcForm({ ...calcForm, area_acres: e.target.value })} />
              </div>
              <div className="field">
                <label>{hi ? 'मिट्टी का प्रकार' : 'Soil Type'}</label>
                <select className="select" value={calcForm.soil_type} onChange={(e) => setCalcForm({ ...calcForm, soil_type: e.target.value })}>
                  <option value="Loamy">Loamy</option>
                  <option value="Clay">Clay</option>
                  <option value="Sandy">Sandy</option>
                </select>
              </div>
            </div>
            <button type="submit" className="btn btn-primary">{hi ? 'अनुमान गणना करें' : 'Calculate Plan'}</button>

            {calcRes && (
              <div style={{ marginTop: 18 }}>
                <div className="grid-3" style={{ gap: 12, marginBottom: 12 }}>
                  <div style={{ background: 'var(--color-surface-alt)', padding: 14, borderRadius: 12 }}>
                    <small>{hi ? 'संदर्भ NPK (kg)' : 'Indicative NPK (kg)'}</small>
                    <div style={{ fontWeight: 800, marginTop: 4 }}>
                      N: {calcRes.fertilizer_estimate_kg.nitrogen_n} • P: {calcRes.fertilizer_estimate_kg.phosphorus_p2o5} • K: {calcRes.fertilizer_estimate_kg.potassium_k2o}
                    </div>
                  </div>
                  <div style={{ background: 'var(--color-surface-alt)', padding: 14, borderRadius: 12 }}>
                    <small>{hi ? 'सिंचाई अंतराल (दिन)' : 'Irrigation Interval (days)'}</small>
                    <div style={{ fontWeight: 800, marginTop: 4 }}>{calcRes.irrigation_plan.recommended_interval_days} days</div>
                  </div>
                  <div style={{ background: 'var(--color-surface-alt)', padding: 14, borderRadius: 12 }}>
                    <small>{hi ? 'अनुमानित पैदावार (क्विंटल)' : 'Indicative Yield (Quintals)'}</small>
                    <div style={{ fontWeight: 800, marginTop: 4 }}>
                      {calcRes.yield_estimate_quintals.low} – {calcRes.yield_estimate_quintals.high} Q
                    </div>
                  </div>
                </div>
                <div className="alert alert-warning">{calcRes.disclaimer}</div>
              </div>
            )}
          </form>

          <div className="card">
            <h2 style={{ margin: '0 0 14px', color: 'var(--color-primary)', display: 'flex', alignItems: 'center', gap: 8 }}>
              <Calendar size={20} /> {hi ? 'मौसमी फसल कैलेंडर' : 'Seasonal Crop Calendar'}
            </h2>
            <div className="grid-3">
              {calendar.map((c) => (
                <div key={c.season} style={{ background: 'var(--color-bg)', padding: 14, borderRadius: 14, border: '1px solid var(--color-border)' }}>
                  <h3 style={{ margin: '0 0 4px', color: 'var(--color-primary)' }}>{c.season}</h3>
                  <small style={{ color: 'var(--color-text-muted)' }}>{c.months}</small>
                  <div style={{ display: 'flex', flexWrap: 'wrap', gap: 5, margin: '8px 0' }}>
                    {c.crops.map((cr) => <span key={cr} className="badge badge-healthy">{cr}</span>)}
                  </div>
                  <p style={{ margin: 0, fontSize: '0.84rem', color: 'var(--color-text-secondary)' }}>{c.tip}</p>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
