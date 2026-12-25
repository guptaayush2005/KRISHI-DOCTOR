import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { AlertCircle, Camera, CheckCircle2, Sprout } from 'lucide-react';
import { api } from '../services/api';
import { useLanguage } from '../context/LanguageContext';

export default function FruitsVegetablesPage() {
  const { language } = useLanguage();
  const hi = language !== 'en';
  const [tab, setTab] = useState('vegetable');
  const [fruits, setFruits] = useState(null);
  const [vegs, setVegs] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    Promise.all([api.fruitsCatalog(), api.vegetablesCatalog()])
      .then(([f, v]) => {
        setFruits(f);
        setVegs(v);
      })
      .catch((err) => setError(err.message || 'Could not load fruit & vegetable catalogs.'))
      .finally(() => setLoading(false));
  }, []);

  const current = tab === 'fruit' ? fruits : vegs;

  return (
    <div className="container section">
      <div className="section-header" style={{ marginBottom: 20 }}>
        <span className="section-eyebrow">
          <Sprout size={14} /> {hi ? 'फल और सब्जी रोग पहचान' : 'Wave 2 • Fruits & Vegetables'}
        </span>
        <h1 className="section-title">
          {hi ? 'फल और सब्जी रोग केंद्र' : 'Fruit & Vegetable Disease Hub'}
        </h1>
        <p className="section-subtitle">
          {hi
            ? 'सिर्फ़ वास्तव में प्रशिक्षित (TRAINED) फसलों को स्कैन के लिए सक्रिय दिखाया गया है — बाकी फसलें आने वाले GPU मॉडल अपडेट में जुड़ेंगी।'
            : 'Honest live status separating TRAINED vegetables (ready to scan now) from COMING SOON fruits and vegetables awaiting GPU training.'}
        </p>
      </div>

      <div style={{ display: 'flex', gap: 10, justifyContent: 'center', marginBottom: 20, flexWrap: 'wrap' }}>
        <button type="button" className={`btn ${tab === 'vegetable' ? 'btn-primary' : 'btn-outline'}`} onClick={() => setTab('vegetable')}>
          {hi ? `सब्जियाँ (${vegs?.crops?.length || 0})` : `Vegetables (${vegs?.crops?.length || 0})`}
        </button>
        <button type="button" className={`btn ${tab === 'fruit' ? 'btn-primary' : 'btn-outline'}`} onClick={() => setTab('fruit')}>
          {hi ? `फल (${fruits?.crops?.length || 0})` : `Fruits (${fruits?.crops?.length || 0})`}
        </button>
      </div>

      {error && <div className="alert alert-danger" style={{ marginBottom: 16 }}>{error}</div>}
      {loading && <div className="skeleton" style={{ height: 220 }} />}

      {!loading && current && (
        <>
          <div className={`alert ${current.trained_count > 0 ? 'alert-info' : 'alert-warning'}`} style={{ marginBottom: 18 }}>
            {current.trained_count > 0 ? <CheckCircle2 size={18} style={{ flexShrink: 0 }} /> : <AlertCircle size={18} style={{ flexShrink: 0 }} />}
            <span>
              {current.trained_count > 0
                ? (hi ? `${current.trained_count} ${tab === 'fruit' ? 'फल' : 'सब्जियाँ'} लाइव AI जांच के लिए TRAINED हैं; ${current.coming_soon_count} COMING SOON हैं।` : `${current.trained_count} trained for live AI scanning; ${current.coming_soon_count} coming soon after GPU training.`)
                : (hi ? `इस श्रेणी की सभी ${current.coming_soon_count} फसलें अभी COMING SOON हैं — गलत अनुमान रोकने के लिए लाइव AI स्कैन बंद रखा गया है।` : `All ${current.coming_soon_count} crops in this category are COMING SOON until real-world GPU training and validation complete.`)}
            </span>
          </div>

          <div className="grid-3">
            {current.crops.map((c) => (
              <article key={c.crop_key} className="card" style={{ display: 'flex', flexDirection: 'column', gap: 6 }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', gap: 8 }}>
                  <strong style={{ color: 'var(--color-primary)' }}>{hi ? c.name_hi : c.name_en}</strong>
                  <span className={`badge ${c.support_status === 'trained' ? 'badge-healthy' : 'badge-neutral'}`}>
                    {c.support_status === 'trained' ? 'TRAINED' : 'SOON'}
                  </span>
                </div>
                <div style={{ fontSize: '0.84rem', color: 'var(--color-text-secondary)' }}>{hi ? c.name_en : c.name_hi}</div>
                <small style={{ fontStyle: 'italic', color: 'var(--color-text-muted)' }}>{c.scientific_name}</small>
                {c.support_status === 'trained' && (
                  <Link to="/scan" className="btn btn-primary btn-sm" style={{ marginTop: 'auto', alignSelf: 'flex-start' }}>
                    <Camera size={14} /> <span>{hi ? 'अभी स्कैन करें' : 'Scan Now'}</span>
                  </Link>
                )}
              </article>
            ))}
          </div>
        </>
      )}
    </div>
  );
}
