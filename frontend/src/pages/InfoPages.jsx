import { useState } from 'react';
import { CheckCircle2, Cpu, Globe2, Leaf, Mail, ShieldCheck } from 'lucide-react';
import { api } from '../services/api';
import { useLanguage } from '../context/LanguageContext';

export function AboutPage() {
  const { t } = useLanguage();
  return (
    <div className="container section" style={{ maxWidth: 880 }}>
      <div className="card" style={{ marginBottom: 20 }}>
        <span className="section-eyebrow">
          <Leaf size={14} /> KRISHI DOCTOR
        </span>
        <h1 className="section-title" style={{ textAlign: 'left' }}>{t('aboutTitle')}</h1>
        <p style={{ color: 'var(--color-text-secondary)', fontSize: '1.02rem' }}>
          {t('footerDesc')}
        </p>

        <div className="grid-3" style={{ marginTop: 22 }}>
          <div style={{ background: 'var(--color-bg)', padding: 18, borderRadius: 14 }}>
            <Cpu size={24} color="var(--color-primary)" />
            <h3 style={{ margin: '10px 0 6px', color: 'var(--color-primary)' }}>EfficientNetV2-S INT8 (ONNX)</h3>
            <p style={{ margin: 0, fontSize: '0.9rem', color: 'var(--color-text-secondary)' }}>
              15 live INT8 ONNX Runtime models covering 257 real AI classes: 242 crop-disease & healthy classes across 65 crops (v3.0 + Wave 6A–6L), 7 insect pests (Wave 3), and 8 nutrient deficiencies (Wave 4), with quality & foliage screening checks.
            </p>
          </div>
          <div style={{ background: 'var(--color-bg)', padding: 18, borderRadius: 14 }}>
            <Globe2 size={24} color="var(--color-primary)" />
            <h3 style={{ margin: '10px 0 6px', color: 'var(--color-primary)' }}>17 Languages (RTL Ready)</h3>
            <p style={{ margin: 0, fontSize: '0.9rem', color: 'var(--color-text-secondary)' }}>
              Accessible across 14 Indian languages (Hindi, English, Bhojpuri, Punjabi, Marathi, Gujarati, Bengali, Tamil, Telugu, Kannada, Malayalam, Odia, Assamese & Urdu RTL) plus Spanish, French, and Arabic RTL.
            </p>
          </div>
          <div style={{ background: 'var(--color-bg)', padding: 18, borderRadius: 14 }}>
            <ShieldCheck size={24} color="var(--color-primary)" />
            <h3 style={{ margin: '10px 0 6px', color: 'var(--color-primary)' }}>Responsible AI</h3>
            <p style={{ margin: 0, fontSize: '0.9rem', color: 'var(--color-text-secondary)' }}>
              Never claims 100% certainty. Low-confidence and non-plant images are flagged honestly, and chemical treatments always advise consulting a local KVK or agronomist.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}

export function ContactPage() {
  const { language, t } = useLanguage();
  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [phone, setPhone] = useState('');
  const [subject, setSubject] = useState('');
  const [message, setMessage] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [sent, setSent] = useState(false);
  const [error, setError] = useState('');

  const handleSubmit = async (e) => {
    e.preventDefault();
    setSubmitting(true);
    setError('');
    setSent(false);
    try {
      await api.contact({ name, email, phone, subject, message, language });
      setSent(true);
      setName('');
      setEmail('');
      setPhone('');
      setSubject('');
      setMessage('');
    } catch (err) {
      setError(err.message || 'Could not send message.');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="container section" style={{ maxWidth: 680 }}>
      <div className="card">
        <span className="section-eyebrow">
          <Mail size={14} /> Support
        </span>
        <h1 className="section-title" style={{ textAlign: 'left', marginBottom: 18 }}>
          {t('contactTitle')}
        </h1>

        {sent && (
          <div className="alert alert-success" style={{ marginBottom: 16 }}>
            <CheckCircle2 size={18} />
            <span>{t('contactSent')}</span>
          </div>
        )}
        {error && <div className="alert alert-danger" style={{ marginBottom: 16 }}>{error}</div>}

        <form onSubmit={handleSubmit}>
          <div className="grid-2">
            <div className="field">
              <label htmlFor="c-name">{t('authName')}</label>
              <input id="c-name" className="input" required value={name} onChange={(e) => setName(e.target.value)} />
            </div>
            <div className="field">
              <label htmlFor="c-email">{t('authEmail')}</label>
              <input id="c-email" type="email" className="input" required value={email} onChange={(e) => setEmail(e.target.value)} />
            </div>
          </div>

          <div className="grid-2">
            <div className="field">
              <label htmlFor="c-phone">{t('authPhone')}</label>
              <input id="c-phone" type="tel" className="input" value={phone} onChange={(e) => setPhone(e.target.value)} />
            </div>
            <div className="field">
              <label htmlFor="c-subject">{t('lblSubject')}</label>
              <input id="c-subject" className="input" required value={subject} onChange={(e) => setSubject(e.target.value)} />
            </div>
          </div>

          <div className="field">
            <label htmlFor="c-msg">{t('lblMessage')}</label>
            <textarea id="c-msg" className="textarea" required value={message} onChange={(e) => setMessage(e.target.value)} />
          </div>

          <button type="submit" className="btn btn-primary btn-lg" disabled={submitting}>
            {t('contactSubmit')}
          </button>
        </form>
      </div>
    </div>
  );
}

export function PrivacyPage() {
  const { t } = useLanguage();
  return (
    <div className="container section" style={{ maxWidth: 820 }}>
      <div className="card">
        <h1 className="section-title" style={{ textAlign: 'left' }}>{t('privacyTitle')}</h1>
        <p style={{ color: 'var(--color-text-secondary)' }}>
          KRISHI DOCTOR stores only the minimum information required to provide crop health analysis and scan history:
        </p>
        <ul style={{ display: 'grid', gap: 10, paddingLeft: 20 }}>
          <li>Uploaded leaf photographs are resized, stored with random UUID filenames, and used only to display your crop reports and compute screening results.</li>
          <li>Account credentials use salted bcrypt password hashes; plaintext passwords are never stored.</li>
          <li>Your preferred language, optional farm location, and saved scan history can be updated or deleted anytime from your Dashboard or Profile.</li>
          <li>Optional live weather lookups send only the city/district name or coordinates you enter to Open-Meteo.</li>
        </ul>
      </div>
    </div>
  );
}

export function TermsPage() {
  const { t } = useLanguage();
  return (
    <div className="container section" style={{ maxWidth: 820 }}>
      <div className="card">
        <h1 className="section-title" style={{ textAlign: 'left' }}>{t('termsTitle')}</h1>
        <div className="alert alert-warning" style={{ marginBottom: 18 }}>
          <ShieldCheck size={20} style={{ flexShrink: 0 }} />
          <span>{t('defaultDisclaimer')}</span>
        </div>
        <ul style={{ display: 'grid', gap: 10, paddingLeft: 20 }}>
          <li>KRISHI DOCTOR provides AI-assisted crop disease screening for educational and decision-support purposes only. It is not a certified agronomic laboratory diagnosis.</li>
          <li>Our live AI stack currently supports 242 crop-disease & healthy classes across 65 crops (15 INT8 ONNX models), 7 insect pest classes, and 8 nutrient-deficiency screening classes (S, Zn, Cu and YOLO bounding-box detection remain coming soon). Results for unsupported crops or unclear photos should not be relied upon.</li>
          <li>Always verify disease identity and chemical pesticide dosages with a qualified local agricultural officer or Krishi Vigyan Kendra (KVK).</li>
          <li>Do not upload illegal, harmful, or non-agricultural content.</li>
        </ul>
      </div>
    </div>
  );
}
