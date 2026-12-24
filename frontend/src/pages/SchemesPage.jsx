import { useEffect, useState } from 'react';
import { ExternalLink, Landmark, ShieldCheck } from 'lucide-react';
import { api } from '../services/api';
import { useLanguage } from '../context/LanguageContext';

export default function SchemesPage() {
  const { language } = useLanguage();
  const hi = language !== 'en';
  const [schemes, setSchemes] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    api
      .listSchemes(language)
      .then((res) => setSchemes(res.schemes || []))
      .finally(() => setLoading(false));
  }, [language]);

  return (
    <div className="container section">
      <div className="section-header" style={{ marginBottom: 26 }}>
        <span className="section-eyebrow"><Landmark size={14} /> Official Govt. Portals</span>
        <h1 className="section-title">
          {hi ? 'सरकारी कृषि योजनाएं' : 'Government Agricultural Schemes'}
        </h1>
        <p className="section-subtitle">
          {hi
            ? 'केवल आधिकारिक सरकारी पोर्टल (.gov.in / jansamarth.in) और अंतिम सत्यापन तिथि के साथ।'
            : 'Verified summaries linking directly to official Government of India portals with last verification date.'}
        </p>
      </div>

      {loading ? (
        <div className="grid-2"><div className="skeleton" style={{ height: 220 }} /><div className="skeleton" style={{ height: 220 }} /></div>
      ) : (
        <div className="grid-2">
          {schemes.map((s) => (
            <article key={s.id} className="card" style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', gap: 10 }}>
                <h2 style={{ margin: 0, fontSize: '1.15rem', color: 'var(--color-primary)' }}>{s.name}</h2>
                <span className="badge badge-healthy" style={{ whiteSpace: 'nowrap' }}>
                  <ShieldCheck size={13} /> {s.last_verified}
                </span>
              </div>
              <p style={{ margin: 0, color: 'var(--color-text-secondary)', fontSize: '0.94rem' }}>{s.description}</p>

              <div>
                <strong style={{ fontSize: '0.88rem', color: 'var(--color-primary)' }}>{hi ? 'पात्रता' : 'Eligibility'}</strong>
                <ul style={{ margin: '4px 0 0', paddingLeft: 18, fontSize: '0.88rem' }}>
                  {s.eligibility.map((x, i) => <li key={i}>{x}</li>)}
                </ul>
              </div>

              <div>
                <strong style={{ fontSize: '0.88rem', color: 'var(--color-primary)' }}>{hi ? 'आवश्यक दस्तावेज' : 'Required Documents'}</strong>
                <ul style={{ margin: '4px 0 0', paddingLeft: 18, fontSize: '0.88rem' }}>
                  {s.documents.map((x, i) => <li key={i}>{x}</li>)}
                </ul>
              </div>

              <div>
                <strong style={{ fontSize: '0.88rem', color: 'var(--color-primary)' }}>{hi ? 'आवेदन प्रक्रिया' : 'How to Apply'}</strong>
                <ol style={{ margin: '4px 0 0', paddingLeft: 18, fontSize: '0.88rem' }}>
                  {s.apply_steps.map((x, i) => <li key={i}>{x}</li>)}
                </ol>
              </div>

              <a
                href={s.official_url}
                target="_blank"
                rel="noopener noreferrer"
                className="btn btn-primary btn-sm"
                style={{ alignSelf: 'flex-start', marginTop: 'auto' }}
              >
                <span>{hi ? 'आधिकारिक पोर्टल खोलें' : 'Visit Official Portal'}</span>
                <ExternalLink size={15} />
              </a>
            </article>
          ))}
        </div>
      )}
    </div>
  );
}
