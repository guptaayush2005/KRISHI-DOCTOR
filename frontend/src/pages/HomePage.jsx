import { Link } from 'react-router-dom';
import {
  Activity,
  ArrowRight,
  Camera,
  CheckCircle2,
  Cpu,
  FileText,
  Globe2,
  Leaf,
  ShieldCheck,
  Sparkles,
  Sprout,
  Upload,
} from 'lucide-react';
import { useLanguage } from '../context/LanguageContext';
import WeatherWidget from '../components/WeatherWidget';

export default function HomePage() {
  const { t } = useLanguage();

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

      {/* SUPPORTED CROPS */}
      <section className="section">
        <div className="container">
          <div className="section-header">
            <span className="section-eyebrow">{t('cropsEyebrow')}</span>
            <h2 className="section-title">{t('cropsTitle')}</h2>
            <p className="section-subtitle">{t('cropsSubtitle')}</p>
          </div>

          <div className="grid-2" style={{ alignItems: 'center' }}>
            <div style={{ display: 'grid', gap: 14 }}>
              <div className="card">
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 8, marginBottom: 6 }}>
                  <h3 style={{ margin: 0, color: 'var(--color-primary)', fontSize: '1.08rem' }}>{t('cropTomato')}</h3>
                  <span className="badge badge-healthy">{t('lblTrained')}</span>
                </div>
                <p style={{ margin: 0, color: 'var(--color-text-secondary)', fontSize: '0.92rem' }}>{t('cropTomatoDesc')}</p>
              </div>
              <div className="card">
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 8, marginBottom: 6 }}>
                  <h3 style={{ margin: 0, color: 'var(--color-primary)', fontSize: '1.08rem' }}>{t('cropPotato')}</h3>
                  <span className="badge badge-healthy">{t('lblTrained')}</span>
                </div>
                <p style={{ margin: 0, color: 'var(--color-text-secondary)', fontSize: '0.92rem' }}>{t('cropPotatoDesc')}</p>
              </div>
              <div className="card">
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 8, marginBottom: 6 }}>
                  <h3 style={{ margin: 0, color: 'var(--color-primary)', fontSize: '1.08rem' }}>{t('cropPepper')}</h3>
                  <span className="badge badge-healthy">{t('lblTrained')}</span>
                </div>
                <p style={{ margin: 0, color: 'var(--color-text-secondary)', fontSize: '0.92rem' }}>{t('cropPepperDesc')}</p>
              </div>
            </div>

            <div
              className="card"
              style={{ padding: 12, borderRadius: 'var(--radius-xl)', overflow: 'hidden' }}
            >
              <img
                src="/images/crops-banner.jpg"
                alt="Healthy tomato, potato, and bell pepper leaves with morning dew"
                style={{ width: '100%', aspectRatio: '1 / 1', objectFit: 'cover', borderRadius: 20 }}
                loading="lazy"
              />
            </div>
          </div>
        </div>
      </section>

      {/* WEATHER RISK WIDGET */}
      <section className="section" style={{ paddingTop: 0 }}>
        <div className="container">
          <WeatherWidget />
        </div>
      </section>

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
