import { Link } from 'react-router-dom';
import { Leaf } from 'lucide-react';
import { useLanguage } from '../context/LanguageContext';

export default function Footer() {
  const { t } = useLanguage();

  return (
    <footer className="footer">
      <div className="container">
        <div className="footer-grid">
          <div>
            <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginBottom: 12 }}>
              <span
                style={{
                  width: 36,
                  height: 36,
                  borderRadius: 10,
                  background: '#22C55E',
                  color: '#052E16',
                  display: 'grid',
                  placeItems: 'center',
                }}
              >
                <Leaf size={20} strokeWidth={2.5} />
              </span>
              <strong style={{ fontSize: '1.15rem', letterSpacing: '-0.01em' }}>
                {t('brandName')}
              </strong>
            </div>
            <p style={{ margin: 0, maxWidth: 360, color: '#dcfce7', fontSize: '0.92rem' }}>
              {t('footerDesc')}
            </p>
          </div>

          <div>
            <h3 style={{ margin: '0 0 12px', fontSize: '0.95rem', color: '#fff' }}>
              {t('footerLinks')}
            </h3>
            <ul style={{ listStyle: 'none', padding: 0, margin: 0, display: 'grid', gap: 8 }}>
              <li><Link to="/">{t('navHome')}</Link></li>
              <li><Link to="/scan">{t('navScan')}</Link></li>
              <li><Link to="/mandi">Live Mandi Rates &amp; New Schemes</Link></li>
              <li><Link to="/radar">Outbreak Alert Radar &amp; Spray Timing</Link></li>
              <li><Link to="/partners">FPO &amp; B2B Partners (Pan-India)</Link></li>
              <li><Link to="/nearby-stores">Nearby Seed &amp; Fertilizer Stores</Link></li>
              <li><Link to="/crops">Global Crop Directory</Link></li>
              <li><Link to="/fruits-veg">Fruits &amp; Vegetables Hub</Link></li>
              <li><Link to="/pests">AI Pest Scanner</Link></li>
              <li><Link to="/pest-library">Pest Information Library</Link></li>
              <li><Link to="/nutrients">Nutrient Deficiency Hub</Link></li>
              <li><Link to="/unified-scan">Unified Global AI Scanner</Link></li>
              <li><Link to="/transparency">AI Model Transparency</Link></li>
              <li><Link to="/monitoring">Crop Monitoring</Link></li>
              <li><Link to="/advisory">Weather & Soil Hub</Link></li>
              <li><Link to="/live-experts">Live Expert Network</Link></li>
              <li><Link to="/expert/auth">Expert Login / Register</Link></li>
              <li><Link to="/sahayata-kendra">Govt Krishi Sahayata Kendra</Link></li>
              <li><Link to="/schemes">Govt. Schemes</Link></li>
              <li><Link to="/community">Farmer Community</Link></li>
              <li><Link to="/assistant">{t('navAssistant')}</Link></li>
              <li><Link to="/dashboard">{t('navDashboard')}</Link></li>
              <li><a href="/downloads/krishi-doctor-v2.0.apk" download="KRISHI-DOCTOR-v2.0.apk">Download Android App v2.0 (.apk)</a></li>
            </ul>
          </div>

          <div>
            <h3 style={{ margin: '0 0 12px', fontSize: '0.95rem', color: '#fff' }}>
              {t('footerLegal')}
            </h3>
            <ul style={{ listStyle: 'none', padding: 0, margin: 0, display: 'grid', gap: 8 }}>
              <li><Link to="/about">{t('navAbout')}</Link></li>
              <li><Link to="/contact">{t('navContact')}</Link></li>
              <li><Link to="/privacy">{t('privacyTitle')}</Link></li>
              <li><Link to="/terms">{t('termsTitle')}</Link></li>
            </ul>
          </div>
        </div>

        <div
          style={{
            paddingTop: 20,
            display: 'flex',
            flexWrap: 'wrap',
            justifyContent: 'space-between',
            gap: 10,
            fontSize: '0.82rem',
            color: '#bbf7d0',
          }}
        >
          <span>{t('footerCopyright')}</span>
          <span>Digital Agriculture Platform • Made for Indian Farmers</span>
        </div>
      </div>
    </footer>
  );
}
