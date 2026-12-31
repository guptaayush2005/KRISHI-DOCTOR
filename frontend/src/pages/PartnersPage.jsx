import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  Building2,
  CheckCircle2,
  Cpu,
  Globe2,
  Handshake,
  IndianRupee,
  MapPin,
  Send,
  ShieldCheck,
  Sprout,
  Users,
} from 'lucide-react';
import { api } from '../services/api';
import { useLanguage } from '../context/LanguageContext';

export default function PartnersPage() {
  const { language } = useLanguage();
  const hi = language === 'hi' || language === 'bho';

  const [metrics, setMetrics] = useState(null);
  const [name, setName] = useState('');
  const [org, setOrg] = useState('');
  const [email, setEmail] = useState('');
  const [phone, setPhone] = useState('');
  const [partnerType, setPartnerType] = useState('FPO / Farmer Producer Organization');
  const [stateRegion, setStateRegion] = useState('');
  const [notes, setNotes] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [sent, setSent] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    api.modelTransparency().then((d) => setMetrics(d?.summary || null)).catch(() => {});
  }, []);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setSubmitting(true);
    try {
      await api.contact({
        name: name.trim(),
        email: email.trim(),
        phone: phone.trim() || undefined,
        subject: `Partner Inquiry: ${partnerType} — ${org.trim() || 'India'}`,
        message: `Organization: ${org}\nType: ${partnerType}\nState/Districts: ${stateRegion}\n\n${notes}`,
        language,
      });
      setSent(true);
      setName(''); setOrg(''); setEmail(''); setPhone(''); setStateRegion(''); setNotes('');
    } catch (err) {
      setError(err.message || (hi ? 'अनुरोध भेजा नहीं जा सका।' : 'Could not send request.'));
    } finally {
      setSubmitting(false);
    }
  };

  const trainedCrops = metrics?.trained_crops ?? 59;
  const totalModels = metrics?.total_live_models ?? 13;
  const totalClasses = metrics?.total_ai_classes ?? 257;

  return (
    <div className="container section">
      {/* HERO */}
      <div className="card" style={{ marginBottom: 22, background: 'linear-gradient(135deg, #052e16 0%, #14532d 100%)', color: '#fff', border: 'none' }}>
        <span className="badge" style={{ background: 'rgba(255,255,255,0.16)', color: '#dcfce7', marginBottom: 12 }}>
          NEXTAAPX • PAN-INDIA AGRITECH PLATFORM
        </span>
        <h1 style={{ margin: '0 0 10px', fontSize: 'clamp(1.6rem, 3.2vw, 2.3rem)', lineHeight: 1.2 }}>
          {hi ? 'FPO, कृषि व्यापार और राज्य स्तर के साझेदारों के लिए' : 'Partner With KRISHI DOCTOR Across Every Indian District'}
        </h1>
        <p style={{ margin: '0 0 18px', color: '#dcfce7', maxWidth: 760, fontSize: '1rem' }}>
          {hi
            ? 'पूरे भारत (सभी 28 राज्य और 8 केंद्र शासित प्रदेश) के FPOs, बीज-खाद डीलर्स, फूड प्रोसेसिंग कंपनियों और KVK / NGOs के लिए AI फसल स्वास्थ्य प्लेटफ़ॉर्म।'
            : 'Scalable, multilingual AI crop-health infrastructure serving FPOs, agri-input dealers, food processors, NGOs, and state agricultural programs across all 28 States & 8 UTs.'}
        </p>
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: 10 }}>
          <a href="#partner-form" className="btn" style={{ background: '#22c55e', color: '#052e16', fontWeight: 700 }}>
            <Handshake size={16} /> <span>{hi ? 'डेमो / साझेदारी अनुरोध' : 'Request FPO / B2B Demo'}</span>
          </a>
          <Link to="/transparency" className="btn" style={{ background: 'rgba(255,255,255,0.14)', color: '#fff', border: '1px solid rgba(255,255,255,0.35)' }}>
            <ShieldCheck size={16} /> <span>{hi ? 'मॉडल पारदर्शिता देखें' : 'Inspect Live AI Metrics'}</span>
          </Link>
        </div>
      </div>

      {/* LIVE VERIFIED METRICS */}
      <div className="grid-4" style={{ gap: 14, marginBottom: 22 }}>
        <div className="card" style={{ textAlign: 'center' }}>
          <Sprout size={22} color="var(--color-primary)" />
          <div style={{ fontSize: '1.9rem', fontWeight: 800, color: 'var(--color-primary)' }}>{trainedCrops}</div>
          <div style={{ fontSize: '0.82rem', color: 'var(--color-text-secondary)' }}>{hi ? 'लाइव AI फसलें (77 कैटलॉग)' : 'Live AI Crops (of 77)'}</div>
        </div>
        <div className="card" style={{ textAlign: 'center' }}>
          <Cpu size={22} color="var(--color-primary)" />
          <div style={{ fontSize: '1.9rem', fontWeight: 800, color: 'var(--color-primary)' }}>{totalClasses}</div>
          <div style={{ fontSize: '0.82rem', color: 'var(--color-text-secondary)' }}>{hi ? `${totalModels} INT8 ONNX मॉडल वर्ग` : `${totalModels} INT8 ONNX Models`}</div>
        </div>
        <div className="card" style={{ textAlign: 'center' }}>
          <Globe2 size={22} color="var(--color-primary)" />
          <div style={{ fontSize: '1.9rem', fontWeight: 800, color: 'var(--color-primary)' }}>17</div>
          <div style={{ fontSize: '0.82rem', color: 'var(--color-text-secondary)' }}>{hi ? 'भाषाएं (Urdu/Arabic RTL सहित)' : 'Languages (incl. RTL)'}</div>
        </div>
        <div className="card" style={{ textAlign: 'center' }}>
          <MapPin size={22} color="var(--color-primary)" />
          <div style={{ fontSize: '1.9rem', fontWeight: 800, color: 'var(--color-primary)' }}>28+8</div>
          <div style={{ fontSize: '0.82rem', color: 'var(--color-text-secondary)' }}>{hi ? 'अखिल भारतीय राज्य व UT कवरेज' : 'Pan-India States & UTs'}</div>
        </div>
      </div>

      {/* WHO WE SERVE + REVENUE MODEL */}
      <div className="grid-2" style={{ gap: 16, marginBottom: 22 }}>
        <div className="card">
          <h2 style={{ margin: '0 0 12px', color: 'var(--color-primary)', display: 'flex', alignItems: 'center', gap: 8, fontSize: '1.12rem' }}>
            <Users size={19} /> {hi ? 'हम किनके साथ काम करते हैं' : 'Who We Partner With'}
          </h2>
          <div style={{ display: 'grid', gap: 10, fontSize: '0.92rem' }}>
            <div><strong>1. FPOs (Farmer Producer Organizations):</strong> {hi ? 'एक साथ 300–2,000 किसानों की फसल जांच, मौसम-आधारित छिड़काव समय और क्षेत्रीय रोग अलर्ट।' : 'Equip 300–2,000 member farmers with disease screening, spray windows, and regional alerts.'}</div>
            <div><strong>2. {hi ? 'बीज व खाद डीलर्स / Agri-Retail' : 'Seed & Fertilizer Dealers'}:</strong> {hi ? 'सत्यापित नज़दीकी स्टोर लिस्टिंग से सीधे किसानों तक पहुंच।' : 'Verified store placement directly inside crop reports and the Nearby Stores finder.'}</div>
            <div><strong>3. {hi ? 'फूड प्रोसेसिंग व शुगर मिल्स' : 'Food Processors & Mills'}:</strong> {hi ? 'कॉन्ट्रैक्ट फार्मिंग नेटवर्क में जल्दी बीमारी पहचान व नुकसान की रोकथाम।' : 'Early foliar-disease alerting across contract-farming clusters.'}</div>
            <div><strong>4. {hi ? 'KVK, NGOs व राज्य कृषि कार्यक्रम' : 'KVKs, NGOs & Agri Programs'}:</strong> {hi ? 'स्थानीय भाषाओं में ज़िम्मेदार व बिना नकली दावों वाली AI सलाह।' : 'Responsible, transparent, multilingual digital extension support.'}</div>
          </div>
        </div>

        <div className="card">
          <h2 style={{ margin: '0 0 12px', color: 'var(--color-primary)', display: 'flex', alignItems: 'center', gap: 8, fontSize: '1.12rem' }}>
            <IndianRupee size={19} /> {hi ? 'पारदर्शी रेवेन्यू मॉडल' : 'Transparent Business Model'}
          </h2>
          <div style={{ display: 'grid', gap: 10, fontSize: '0.92rem' }}>
            <div><strong>B2B FPO / Enterprise SaaS:</strong> {hi ? 'FPO और कंपनियों के लिए मासिक डैशबोर्ड व बल्क रिपोर्टिंग प्लान।' : 'Monthly subscription dashboards for FPOs, cooperatives, and contract-farming teams.'}</div>
            <div><strong>Verified Store Lead-Gen:</strong> {hi ? 'बीज-खाद भंडारों के लिए वेरिफ़ाइड लिस्टिंग व ऑर्डर लीड्स।' : 'Commission/listing partnerships with verified local agri-input stores.'}</div>
            <div><strong>Expert Consultation Commission:</strong> {hi ? 'पेमेंट गेटवे KYC पूरा होने के बाद पेड विशेषज्ञ सलाह पर प्लेटफ़ॉर्म शुल्क।' : 'Platform fee on paid farmer–agronomist consultations (activated post-KYC).'}</div>
            <div><strong>Developer / Partner API:</strong> {hi ? 'अन्य कृषि ऐप्स व व्हाट्सऐप बॉट्स के लिए ONNX AI इंफ़रेंस API।' : 'Managed REST API access to our 13 quantized INT8 crop/pest/nutrient models.'}</div>
          </div>
        </div>
      </div>

      {/* PARTNERSHIP INQUIRY FORM */}
      <div id="partner-form" className="card">
        <h2 style={{ margin: '0 0 6px', color: 'var(--color-primary)', display: 'flex', alignItems: 'center', gap: 8, fontSize: '1.15rem' }}>
          <Building2 size={19} /> {hi ? 'FPO / पार्टनरशिप डेमो अनुरोध' : 'Request a Partnership / FPO Demo'}
        </h2>
        <p style={{ margin: '0 0 16px', fontSize: '0.9rem', color: 'var(--color-text-secondary)' }}>
          {hi ? 'भारत के किसी भी ज़िले से अपना विवरण भेजें — हमारी NEXTAAPX टीम सीधे संपर्क करेगी।' : 'Available across every district in India. Submit your organization details and our NEXTAAPX team will follow up.'}
        </p>

        {sent ? (
          <div className="alert alert-info">
            <CheckCircle2 size={20} style={{ flexShrink: 0 }} />
            <span>{hi ? 'धन्यवाद! आपका साझेदारी अनुरोध सुरक्षित रूप से दर्ज हो गया है।' : 'Thank you! Your partnership inquiry has been saved securely.'}</span>
          </div>
        ) : (
          <form onSubmit={handleSubmit} style={{ display: 'grid', gap: 12 }}>
            <div className="grid-2" style={{ gap: 12 }}>
              <input className="input" required placeholder={hi ? 'आपका पूरा नाम *' : 'Your full name *'} value={name} onChange={(e) => setName(e.target.value)} />
              <input className="input" required placeholder={hi ? 'FPO / कंपनी / संस्था का नाम *' : 'FPO / Company / Org name *'} value={org} onChange={(e) => setOrg(e.target.value)} />
            </div>
            <div className="grid-2" style={{ gap: 12 }}>
              <input className="input" type="email" required placeholder={hi ? 'ईमेल पता *' : 'Email address *'} value={email} onChange={(e) => setEmail(e.target.value)} />
              <input className="input" placeholder={hi ? 'मोबाइल नंबर (वैकल्पिक)' : 'Mobile number (optional)'} value={phone} onChange={(e) => setPhone(e.target.value)} />
            </div>
            <div className="grid-2" style={{ gap: 12 }}>
              <select className="input" value={partnerType} onChange={(e) => setPartnerType(e.target.value)}>
                <option>FPO / Farmer Producer Organization</option>
                <option>Seed / Fertilizer Dealer or Brand</option>
                <option>Food Processor / Sugar Mill</option>
                <option>NGO / KVK / State Agri Dept</option>
                <option>Investor / Strategic Partner</option>
              </select>
              <input className="input" placeholder={hi ? 'राज्य व ज़िले (जैसे: UP, MP, Maharashtra)' : 'States & Districts (e.g. UP, MP, Maharashtra)'} value={stateRegion} onChange={(e) => setStateRegion(e.target.value)} />
            </div>
            <textarea className="input" rows={3} required placeholder={hi ? 'आपकी आवश्यकता / कितने किसान जुड़े हैं? *' : 'Tell us about your team / approximate farmers covered *'} value={notes} onChange={(e) => setNotes(e.target.value)} />
            {error && <div className="alert alert-danger">{error}</div>}
            <button type="submit" className="btn btn-primary" disabled={submitting} style={{ justifySelf: 'start' }}>
              <Send size={16} /> <span>{submitting ? (hi ? 'भेजा जा रहा है...' : 'Submitting...') : (hi ? 'अनुरोध भेजें' : 'Submit Partnership Inquiry')}</span>
            </button>
          </form>
        )}
      </div>
    </div>
  );
}
