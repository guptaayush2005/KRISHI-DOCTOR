import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  Activity,
  ArrowRight,
  Camera,
  CheckCircle2,
  Cpu,
  Download,
  FileText,
  Globe2,
  Leaf,
  ShieldCheck,
  Smartphone,
  Sparkles,
  Sprout,
  Upload,
} from 'lucide-react';
import { useLanguage } from '../context/LanguageContext';
import { api } from '../services/api';
import { isNativeApp } from '../utils/mobile';
import WeatherWidget from '../components/WeatherWidget';

export default function HomePage() {
  const { t, language } = useLanguage();
  const hi = language === 'hi' || language === 'bho';
  const [supportedCrops, setSupportedCrops] = useState([]);
  const [cropsLoading, setCropsLoading] = useState(true);
  const [cropsError, setCropsError] = useState(false);

  useEffect(() => {
    let active = true;
    setCropsLoading(true);
    setCropsError(false);
    api
      .diseases(language)
      .then((res) => {
        if (!active) return;
        const grouped = new Map();
        for (const item of res?.diseases || []) {
          const ck = item.crop_key || item.crop_name || 'other';
          if (!grouped.has(ck)) {
            grouped.set(ck, {
              crop_key: ck,
              crop_name: item.crop_name || ck,
              total: 0,
              disease_count: 0,
              has_healthy: false,
            });
          }
          const rec = grouped.get(ck);
          rec.total += 1;
          if (item.is_healthy || String(item.key || '').toLowerCase().includes('healthy')) {
            rec.has_healthy = true;
          } else {
            rec.disease_count += 1;
          }
        }
        const sorted = Array.from(grouped.values()).sort((a, b) => {
          if (b.disease_count !== a.disease_count) return b.disease_count - a.disease_count;
          return a.crop_name.localeCompare(b.crop_name);
        });
        setSupportedCrops(sorted);
      })
      .catch(() => {
        if (active) setCropsError(true);
      })
      .finally(() => {
        if (active) setCropsLoading(false);
      });
    return () => {
      active = false;
    };
  }, [language]);
  const showApkDownload = !isNativeApp();
  const apkUrl = '/downloads/krishi-doctor-v2.0.apk';
  const apkLegacyUrl = '/downloads/krishi-doctor.apk';
  const mandiBtnLabel =
    language === 'ar'
      ? 'أسعار السوق والبرامج الحكومية'
      : language === 'es'
      ? 'Precios de mercado y programas'
      : language === 'fr'
      ? 'Prix du marché et programmes'
      : hi
      ? 'लाइव मंडी भाव और नई योजनाएं'
      : 'Live Mandi Rates & Schemes';
  const apkBtnLabel =
    language === 'ar'
      ? 'تحميل تطبيق أندرويد'
      : language === 'es'
      ? 'Descargar app Android'
      : language === 'fr'
      ? 'Télécharger l’app Android'
      : hi
      ? 'Android App डाउनलोड करें'
      : 'Download Android App';

  const features = [
    { icon: Cpu, title: t('feat1Title'), desc: t('feat1Desc'), box: '' },
    { icon: Globe2, title: t('feat2Title'), desc: t('feat2Desc'), box: 'icon-box-green' },
    { icon: Sprout, title: t('feat3Title'), desc: t('feat3Desc'), box: 'icon-box-yellow' },
    { icon: Activity, title: t('feat4Title'), desc: t('feat4Desc'), box: '' },
  ];

  const steps = [
    { num: '01', icon: Upload, title: t('step1Title'), desc: t('step1Desc') },
    { num: '02', icon: Camera, title: t('step2Title'), desc: t('step2Desc') },
    { num: '03', icon: FileText, title: t('step3Title'), desc: t('step3Desc') },
  ];

  return (
    <div>
      {/* HERO */}
      <section className="hero">
        <div className="container hero-grid">
          <div>
            <div className="hero-pill">
              <Sparkles size={15} />
              <span>{t('heroPill')}</span>
            </div>

            <h1 className="hero-title">{t('heroTitle')}</h1>
            <p className="hero-subtitle">{t('heroSubtitle')}</p>

            <div className="hero-ctas">
              <Link to="/scan" className="btn btn-primary btn-lg">
                <Camera size={20} />
                <span>{t('heroCtaPrimary')}</span>
                <ArrowRight size={18} />
              </Link>
              <a href="#how-it-works" className="btn btn-outline btn-lg">
                {t('heroCtaSecondary')}
              </a>
              <Link to="/mandi" className="btn btn-secondary btn-lg">
                <span>{mandiBtnLabel}</span>
              </Link>
              {showApkDownload && (
                <a
                  href={apkUrl}
                  download="KRISHI-DOCTOR-v2.0.apk"
                  className="btn btn-outline btn-lg"
                  style={{ borderColor: 'var(--color-primary)', color: 'var(--color-primary)' }}
                >
                  <Download size={18} />
                  <span>{apkBtnLabel}</span>
                </a>
              )}
            </div>

            <div className="hero-trust">
              <span className="hero-trust-item">
                <CheckCircle2 size={16} color="var(--color-secondary-dark)" />
                {t('heroTrust1')}
              </span>
              <span className="hero-trust-item">
                <CheckCircle2 size={16} color="var(--color-secondary-dark)" />
                {t('heroTrust2')}
              </span>
              <span className="hero-trust-item">
                <CheckCircle2 size={16} color="var(--color-secondary-dark)" />
                {t('heroTrust3')}
              </span>
            </div>
          </div>

          <div className="hero-visual">
            <div className="hero-image-card">
              <img
                src="/images/hero-farmer-scan.jpg"
                alt="Farmer using a smartphone to scan a diseased plant leaf in a sunlit field"
                loading="eager"
              />
              <div className="hero-float-badge">
                <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
                  <span
                    style={{
                      width: 38,
                      height: 38,
                      borderRadius: 12,
                      background: 'var(--color-secondary-soft)',
                      color: 'var(--color-primary)',
                      display: 'grid',
                      placeItems: 'center',
                      flexShrink: 0,
                    }}
                  >
                    <Leaf size={20} />
                  </span>
                  <div>
                    <div className="hero-float-title">{t('heroFloatTitle')}</div>
                    <div className="hero-float-sub">{t('heroFloatSub')}</div>
                  </div>
                </div>
                <span className="badge badge-healthy">{t('lblAiReady')}</span>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* QUICK 3-MODE DIAGNOSIS LAUNCHER */}
      <section className="section" style={{ paddingTop: 24, paddingBottom: 16 }}>
        <div className="container">
          <div className="grid-3" style={{ gap: 14 }}>
            <Link to="/scan" className="card" style={{ display: 'flex', alignItems: 'center', gap: 14, padding: 18, borderColor: 'var(--color-primary-border)' }}>
              <span className="icon-box" style={{ flexShrink: 0 }}><Camera size={22} /></span>
              <div>
                <strong style={{ display: 'block', color: 'var(--color-primary)' }}>{hi ? '1. फसल रोग जांच' : '1. Crop Disease'}</strong>
                <small style={{ color: 'var(--color-text-secondary)' }}>{hi ? '65 फसलें • 242 रोग/स्वस्थ वर्ग' : '65 crops • 242 disease/healthy classes'}</small>
              </div>
            </Link>
            <Link to="/pests" className="card" style={{ display: 'flex', alignItems: 'center', gap: 14, padding: 18, borderColor: 'var(--color-primary-border)' }}>
              <span className="icon-box icon-box-yellow" style={{ flexShrink: 0 }}><Sprout size={22} /></span>
              <div>
                <strong style={{ display: 'block', color: 'var(--color-primary)' }}>{hi ? '2. कीट पहचान' : '2. Pest Detection'}</strong>
                <small style={{ color: 'var(--color-text-secondary)' }}>{hi ? '7 प्रमुख कृषि कीट' : '7 major agricultural pests'}</small>
              </div>
            </Link>
            <Link to="/nutrients" className="card" style={{ display: 'flex', alignItems: 'center', gap: 14, padding: 18, borderColor: 'var(--color-primary-border)' }}>
              <span className="icon-box icon-box-green" style={{ flexShrink: 0 }}><Leaf size={22} /></span>
              <div>
                <strong style={{ display: 'block', color: 'var(--color-primary)' }}>{hi ? '3. पोषक तत्व कमी' : '3. Nutrient Deficiency'}</strong>
                <small style={{ color: 'var(--color-text-secondary)' }}>{hi ? '8 पोषक तत्व जांच (B, Ca, Fe, Mg, Mn, N, P, K)' : '8 visual deficiency classes'}</small>
              </div>
            </Link>
          </div>
        </div>
      </section>

      {/* FEATURES */}
      <section className="section">
        <div className="container">
          <div className="section-header">
            <span className="section-eyebrow">{t('featuresEyebrow')}</span>
            <h2 className="section-title">{t('featuresTitle')}</h2>
            <p className="section-subtitle">{t('featuresSubtitle')}</p>
          </div>

          <div className="grid-4">
            {features.map((f, idx) => {
              const Icon = f.icon;
              return (
                <article key={idx} className="card card-hover">
                  <div className={`icon-box ${f.box}`}>
                    <Icon size={24} />
                  </div>
                  <h3 style={{ margin: '0 0 8px', fontSize: '1.08rem', color: 'var(--color-primary)' }}>
                    {f.title}
                  </h3>
                  <p style={{ margin: 0, color: 'var(--color-text-secondary)', fontSize: '0.92rem' }}>
                    {f.desc}
                  </p>
                </article>
              );
            })}
          </div>
        </div>
      </section>

      {/* HOW IT WORKS */}
      <section
        id="how-it-works"
        className="section"
        style={{ background: '#fff', borderTop: '1px solid var(--color-border)', borderBottom: '1px solid var(--color-border)' }}
      >
        <div className="container">
          <div className="section-header">
            <span className="section-eyebrow">{t('howEyebrow')}</span>
            <h2 className="section-title">{t('howTitle')}</h2>
          </div>

          <div className="grid-3">
            {steps.map((s) => {
              const Icon = s.icon;
              return (
                <div key={s.num} className="card" style={{ position: 'relative', background: 'var(--color-bg)' }}>
                  <div
                    style={{
                      display: 'flex',
                      justifyContent: 'space-between',
                      alignItems: 'center',
                      marginBottom: 14,
                    }}
                  >
                    <div className="icon-box" style={{ marginBottom: 0 }}>
                      <Icon size={22} />
                    </div>
                    <span
                      style={{
                        fontSize: '1.65rem',
                        fontWeight: 800,
                        color: 'var(--color-primary-border)',
                      }}
                    >
                      {s.num}
                    </span>
                  </div>
                  <h3 style={{ margin: '0 0 8px', fontSize: '1.12rem', color: 'var(--color-primary)' }}>
                    {s.title}
                  </h3>
                  <p style={{ margin: 0, color: 'var(--color-text-secondary)', fontSize: '0.94rem' }}>
                    {s.desc}
                  </p>
                </div>
              );
            })}
          </div>
        </div>
      </section>

      {/* SUPPORTED CROPS — DYNAMIC FROM LIVE BACKEND MODEL */}
      <section className="section">
        <div className="container">
          <div className="section-header">
            <span className="section-eyebrow">{t('cropsEyebrow')}</span>
            <h2 className="section-title">
              {supportedCrops.length > 0
                ? hi
                  ? `हमारे AI मॉडल द्वारा समर्थित सभी ${supportedCrops.length} फसलें`
                  : `All ${supportedCrops.length} Crops Supported by Our Live AI Model`
                : t('cropsTitle')}
            </h2>
            <p className="section-subtitle">{t('cropsSubtitle')}</p>
          </div>

          {cropsLoading && (
            <div className="grid-4" style={{ gap: 12 }}>
              {[1, 2, 3, 4].map((n) => (
                <div key={n} className="skeleton" style={{ height: 84, borderRadius: 14 }} />
              ))}
            </div>
          )}

          {!cropsLoading && cropsError && (
            <div className="alert alert-warning">
              {hi
                ? 'फसलों की लाइव सूची अभी लोड नहीं हुई। कृपया नीचे "सभी फसलें देखें" पर क्लिक करें।'
                : 'Could not load the live supported crop list right now. View the full catalog below.'}
            </div>
          )}

          {!cropsLoading && supportedCrops.length > 0 && (
            <>
              <div
                className="grid-4"
                style={{ gap: 12, marginBottom: 18 }}
              >
                {supportedCrops.map((c) => {
                  const hasDiseases = c.disease_count > 0;
                  return (
                    <Link
                      key={c.crop_key}
                      to="/scan"
                      className="card card-hover"
                      style={{ padding: 14, display: 'flex', flexDirection: 'column', gap: 6 }}
                    >
                      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', gap: 6 }}>
                        <strong style={{ color: 'var(--color-primary)', fontSize: '0.98rem' }}>
                          {c.crop_name}
                        </strong>
                        <span className={`badge ${hasDiseases ? 'badge-healthy' : 'badge-neutral'}`} style={{ fontSize: '0.7rem', flexShrink: 0 }}>
                          {hasDiseases ? t('lblTrained') : hi ? 'केवल स्वस्थ' : 'Healthy Only'}
                        </span>
                      </div>
                      <small style={{ color: 'var(--color-text-secondary)', fontSize: '0.8rem' }}>
                        {hasDiseases
                          ? hi
                            ? `${c.disease_count} रोग वर्ग${c.has_healthy ? ' + स्वस्थ' : ''}`
                            : `${c.disease_count} disease${c.disease_count > 1 ? 's' : ''}${c.has_healthy ? ' + healthy' : ''}`
                          : hi
                          ? 'अभी केवल स्वस्थ पत्ती वर्ग प्रशिक्षित'
                          : 'Healthy-leaf screening only'}
                      </small>
                    </Link>
                  );
                })}
              </div>

              <div style={{ display: 'flex', flexWrap: 'wrap', gap: 10, justifyContent: 'center' }}>
                <Link to="/fruits-veg" className="btn btn-primary btn-sm">
                  {hi ? 'फल और सब्जियां (44 सूचीबद्ध)' : 'Fruits & Vegetables Hub'}
                </Link>
                <Link to="/crops" className="btn btn-outline btn-sm">
                  {hi ? 'सभी 77 वैश्विक फसलें देखें' : 'Browse All 77 Catalog Crops'}
                </Link>
                <Link to="/pests" className="btn btn-outline btn-sm">
                  {hi ? '7 प्रमुख कीट स्कैनर' : '7-Pest AI Scanner'}
                </Link>
                <Link to="/nutrients" className="btn btn-outline btn-sm">
                  {hi ? '8 पोषक तत्व जांच' : '8-Nutrient Screening'}
                </Link>
                <Link to="/transparency" className="btn btn-ghost btn-sm">
                  {hi ? 'AI मॉडल पारदर्शिता रिपोर्ट' : 'Model Transparency'}
                </Link>
              </div>
            </>
          )}
        </div>
      </section>

      {/* WEATHER RISK WIDGET */}
      <section className="section" style={{ paddingTop: 0 }}>
        <div className="container">
          <WeatherWidget />
        </div>
      </section>

      {/* ANDROID APP DOWNLOAD SECTION */}
      {showApkDownload && (
        <section id="download-app" className="section" style={{ paddingTop: 0 }}>
          <div className="container">
            <div
              className="card grid-2"
              style={{
                gap: 20,
                alignItems: 'center',
                padding: '20px',
                border: '1px solid #bbf7d0',
                background: '#f0fdf4',
              }}
            >
              <div>
                <div
                  style={{
                    display: 'inline-flex',
                    alignItems: 'center',
                    gap: 8,
                    padding: '4px 12px',
                    borderRadius: 999,
                    background: '#dcfce7',
                    color: 'var(--color-primary)',
                    fontSize: '0.82rem',
                    fontWeight: 700,
                    marginBottom: 12,
                  }}
                >
                  <Smartphone size={15} />
                  <span>{hi ? 'Android मोबाइल ऐप (APK)' : 'Android Mobile App (APK)'}</span>
                </div>
                <h2 style={{ margin: '0 0 10px', fontSize: 'clamp(1.3rem, 2.5vw, 1.75rem)', color: 'var(--color-primary)' }}>
                  {hi ? 'अपने फ़ोन में KRISHI DOCTOR ऐप चलाएँ' : 'Install KRISHI DOCTOR on Your Android Phone'}
                </h2>
                <p style={{ margin: '0 0 16px', color: 'var(--color-text-secondary)', fontSize: '0.94rem', lineHeight: 1.6 }}>
                  {hi
                    ? 'सीधा कैमरा स्कैन, लाइव विशेषज्ञ चैट, मौसम अलर्ट और ऑफ़लाइन रिपोर्ट देखने की सुविधा — सीधे वेबसाइट से सुरक्षित APK डाउनलोड करें।'
                    : 'Direct camera leaf scanning, live expert chat, weather alerts, and offline saved reports — download the official APK directly from this website.'}
                </p>
                <div style={{ display: 'flex', flexWrap: 'wrap', gap: 10, fontSize: '0.82rem', color: 'var(--color-primary)', fontWeight: 600 }}>
                  <span className="badge badge-healthy">v2.0.1</span>
                  <span className="badge badge-healthy">12.8 MB</span>
                  <span className="badge badge-healthy">Android 8.0+</span>
                  <span className="badge badge-healthy">{hi ? 'मुफ़्त' : 'Free'}</span>
                </div>
              </div>

              <div style={{ display: 'grid', gap: 12, justifyItems: 'start' }}>
                <a
                  href={apkUrl}
                  download="KRISHI-DOCTOR-v2.0.apk"
                  className="btn btn-primary btn-lg"
                  style={{ width: '100%', justifyContent: 'center' }}
                >
                  <Download size={20} />
                  <span>{hi ? 'APK v2.0.1 डाउनलोड करें (KRISHI-DOCTOR-v2.0.apk)' : 'Download APK v2.0.1 (KRISHI-DOCTOR-v2.0.apk)'}</span>
                </a>
                <a
                  href={apkLegacyUrl}
                  download="KRISHI-DOCTOR-v1.0.apk"
                  style={{ fontSize: '0.78rem', color: 'var(--color-text-muted)', textDecoration: 'underline' }}
                >
                  {hi ? 'पुराना संस्करण डाउनलोड करें (v1.0)' : 'Download previous version (v1.0)'}
                </a>
                <div
                  style={{
                    width: '100%',
                    padding: '12px 14px',
                    borderRadius: 12,
                    background: '#fff',
                    border: '1px solid #dcfce7',
                    fontSize: '0.82rem',
                    color: 'var(--color-text-secondary)',
                    lineHeight: 1.55,
                  }}
                >
                  <strong style={{ color: 'var(--color-primary)', display: 'block', marginBottom: 4 }}>
                    {hi ? 'इंस्टॉल कैसे करें:' : 'How to install:'}
                  </strong>
                  {hi
                    ? '1. APK डाउनलोड करें → 2. फ़ाइल खोलें → 3. "Install unknown apps" की अनुमति दें → 4. Install दबाएँ।'
                    : '1. Download APK → 2. Open the file → 3. Allow "Install unknown apps" → 4. Tap Install.'}
                </div>
              </div>
            </div>
          </div>
        </section>
      )}

      {/* RESPONSIBLE AI DISCLAIMER & CTA */}
      <section className="section" style={{ paddingTop: 0 }}>
        <div className="container">
          <div className="alert alert-warning" style={{ alignItems: 'center', marginBottom: 24 }}>
            <ShieldCheck size={22} style={{ flexShrink: 0 }} />
            <div>
              <strong>{t('disclaimerLabel')}:</strong> {t('defaultDisclaimer')}
            </div>
          </div>

          <div
            className="card"
            style={{
              background: 'var(--color-primary)',
              color: '#fff',
              textAlign: 'center',
              padding: '36px 24px',
              border: 'none',
            }}
          >
            <h2 style={{ margin: '0 0 10px', fontSize: 'clamp(1.4rem, 3vw, 2rem)' }}>
              {t('heroTitle')}
            </h2>
            <p style={{ margin: '0 auto 22px', maxWidth: 560, color: '#dcfce7' }}>
              {t('heroSubtitle')}
            </p>
            <div style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'center', gap: 12 }}>
              <Link to="/scan" className="btn btn-secondary btn-lg">
                <Camera size={19} />
                <span>{t('heroCtaPrimary')}</span>
              </Link>
              <Link
                to="/assistant"
                className="btn btn-lg"
                style={{ background: 'rgba(255,255,255,0.14)', color: '#fff', border: '1px solid rgba(255,255,255,0.3)' }}
              >
                {t('navAssistant')}
              </Link>
            </div>
          </div>
        </div>
      </section>
    </div>
  );
}
