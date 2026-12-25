import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { ExternalLink, Landmark, PhoneCall, Search, ShieldCheck, TrendingUp } from 'lucide-react';
import { api } from '../services/api';
import { useLanguage } from '../context/LanguageContext';

export default function GovtHelpCenterPage() {
  const { language } = useLanguage();
  const hi = language !== 'en';
  const [services, setServices] = useState([]);
  const [helplines, setHelplines] = useState([]);
  const [updates, setUpdates] = useState([]);
  const [level, setLevel] = useState('');
  const [search, setSearch] = useState('');
  const [tab, setTab] = useState('services');

  useEffect(() => {
    api.govtServices(language).then((r) => setServices(r.services || [])).catch(() => {});
    api.govtSchemeUpdates({ lang: hi ? 'hi' : 'en', limit: 12 }).then((r) => setUpdates(r.updates || [])).catch(() => {});
  }, [language, hi]);

  useEffect(() => {
    api.govtHelplines({ level, search: search.trim() }).then((r) => setHelplines(r.helplines || [])).catch(() => {});
  }, [level, search]);

  return (
    <div className="container section">
      <div className="section-header" style={{ marginBottom: 22 }}>
        <span className="section-eyebrow"><Landmark size={14} /> Official Govt. Sources Only</span>
        <h1 className="section-title">
          {hi ? 'सरकारी कृषि सहायता केंद्र' : 'Government Krishi Sahayata Kendra'}
        </h1>
        <p className="section-subtitle">
          {hi
            ? 'केवल सत्यापित आधिकारिक सरकारी पोर्टल और हेल्पलाइन नंबर। हम आपकी ओर से आवेदन जमा करने का दावा नहीं करते।'
            : 'Verified official Government of India agricultural services and helplines with one-tap calling. KRISHI DOCTOR never claims to submit applications without authorized integration.'}
        </p>
      </div>

      <div className="tabs" style={{ maxWidth: 680, margin: '0 auto 24px', flexWrap: 'wrap' }}>
        <button type="button" className={`tab-btn${tab === 'services' ? ' active' : ''}`} onClick={() => setTab('services')}>
          {hi ? 'सरकारी सेवाएं' : 'Govt. Services'} ({services.length})
        </button>
        <button type="button" className={`tab-btn${tab === 'updates' ? ' active' : ''}`} onClick={() => setTab('updates')}>
          {hi ? 'ताज़ा योजनाएं (ऑटो)' : 'Latest Schemes (Auto)'} ({updates.length})
        </button>
        <button type="button" className={`tab-btn${tab === 'helplines' ? ' active' : ''}`} onClick={() => setTab('helplines')}>
          {hi ? 'हेल्पलाइन डायरेक्टरी' : 'Helpline Directory'} ({helplines.length})
        </button>
        <Link to="/mandi" className="tab-btn" style={{ display: 'inline-flex', alignItems: 'center', gap: 5, textDecoration: 'none' }}>
          <TrendingUp size={14} /> {hi ? 'मंडी भाव' : 'Mandi Rates'}
        </Link>
      </div>

      {tab === 'updates' && (
        <div className="grid-2" style={{ gap: 14 }}>
          {updates.map((u) => (
            <a key={u.id} href={u.source_url} target="_blank" rel="noopener noreferrer" className="card card-hover" style={{ display: 'flex', flexDirection: 'column', gap: 8, color: 'inherit', textDecoration: 'none' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 8, flexWrap: 'wrap' }}>
                <span className={`badge ${u.is_official_pib ? 'badge-healthy' : 'badge-info'}`}>
                  {u.is_official_pib ? '✓ Official PIB' : (hi ? 'ताज़ा अपडेट' : 'Live Update')}
                </span>
                <span style={{ fontSize: '0.76rem', color: 'var(--color-text-muted)' }}>{u.published_at ? u.published_at.slice(0, 16) : ''}</span>
              </div>
              <strong style={{ color: 'var(--color-primary)', fontSize: '0.96rem', lineHeight: 1.4 }}>{u.title}</strong>
              <span style={{ fontSize: '0.78rem', color: 'var(--color-text-muted)', marginTop: 'auto' }}>{u.source_name} • {hi ? 'पढ़ें →' : 'Read →'}</span>
            </a>
          ))}
          {updates.length === 0 && (
            <div className="card" style={{ color: 'var(--color-text-muted)' }}>No recent scheme announcements loaded yet.</div>
          )}
        </div>
      )}

      {tab === 'services' && (
        <div className="grid-2">
          {services.map((s) => (
            <article key={s.id} className="card" style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', gap: 8 }}>
                <h2 style={{ margin: 0, fontSize: '1.12rem', color: 'var(--color-primary)' }}>{s.name}</h2>
                <span className="badge badge-healthy" style={{ whiteSpace: 'nowrap' }}>
                  <ShieldCheck size={12} /> {s.last_verified}
                </span>
              </div>
              <p style={{ margin: 0, fontSize: '0.92rem', color: 'var(--color-text-secondary)' }}>{s.description}</p>
              <div style={{ fontSize: '0.86rem' }}><strong>{hi ? 'पात्रता:' : 'Eligibility:'}</strong> {s.eligibility}</div>
              <div style={{ fontSize: '0.86rem' }}><strong>{hi ? 'लाभ:' : 'Benefits:'}</strong> {s.benefits}</div>
              <div style={{ fontSize: '0.86rem' }}><strong>{hi ? 'दस्तावेज:' : 'Documents:'}</strong> {s.documents}</div>
              <div style={{ fontSize: '0.86rem' }}><strong>{hi ? 'आवेदन प्रक्रिया:' : 'How to Apply:'}</strong> {s.apply_steps}</div>
              {s.contact_info && <div className="badge badge-info" style={{ alignSelf: 'flex-start' }}>{s.contact_info}</div>}
              <a href={s.official_url} target="_blank" rel="noopener noreferrer" className="btn btn-primary btn-sm" style={{ alignSelf: 'flex-start', marginTop: 'auto' }}>
                <span>{hi ? 'आधिकारिक पोर्टल खोलें' : 'Open Official Website'}</span>
                <ExternalLink size={14} />
              </a>
            </article>
          ))}
        </div>
      )}

      {tab === 'helplines' && (
        <div className="card">
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: 10, marginBottom: 16 }}>
            <div style={{ position: 'relative', flex: '1 1 240px' }}>
              <Search size={16} style={{ position: 'absolute', left: 12, top: '50%', transform: 'translateY(-50%)', color: 'var(--color-text-muted)' }} />
              <input className="input" style={{ paddingLeft: 36 }} placeholder={hi ? 'हेल्पलाइन, राज्य या नंबर खोजें...' : 'Search helpline, state, or number...'} value={search} onChange={(e) => setSearch(e.target.value)} />
            </div>
            <select className="select" style={{ maxWidth: 200 }} value={level} onChange={(e) => setLevel(e.target.value)}>
              <option value="">{hi ? 'सभी स्तर' : 'All Levels'}</option>
              <option value="kcc">Kisan Call Centre</option>
              <option value="central">Central Govt.</option>
              <option value="state">State Dept.</option>
              <option value="district">District Office</option>
            </select>
          </div>

          <div className="grid-2">
            {helplines.map((h) => (
              <div key={h.id} style={{ background: 'var(--color-bg)', border: '1px solid var(--color-border)', borderRadius: 14, padding: 14, display: 'flex', flexDirection: 'column', gap: 6 }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 8 }}>
                  <strong style={{ color: 'var(--color-primary)' }}>{h.name}</strong>
                  <span className="badge badge-neutral" style={{ textTransform: 'uppercase' }}>{h.level}</span>
                </div>
                <div style={{ fontSize: '0.84rem', color: 'var(--color-text-secondary)' }}>
                  {h.state}{h.district ? ` • ${h.district}` : ''}{h.hours ? ` • ${h.hours}` : ''}
                </div>
                <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginTop: 4 }}>
                  <a href={`tel:${h.phone.replace(/[^0-9+]/g, '')}`} className="btn btn-secondary btn-sm">
                    <PhoneCall size={14} /> <span>{h.phone}</span>
                  </a>
                  {h.toll_free && <span className="badge badge-healthy">Toll-Free</span>}
                </div>
                <small style={{ color: 'var(--color-text-muted)' }}>
                  Source: {h.official_source} • Verified: {h.last_verified}
                </small>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
