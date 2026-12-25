import { useEffect, useState } from 'react';
import { Link, useLocation, useNavigate, useParams } from 'react-router-dom';
import {
  AlertTriangle,
  ArrowLeft,
  Bookmark,
  BookmarkCheck,
  CheckCircle2,
  CloudRain,
  Download,
  Droplets,
  Leaf,
  MessageSquare,
  Printer,
  ShieldAlert,
  Sparkles,
  Sprout,
} from 'lucide-react';
import { api, resolveMediaUrl } from '../services/api';
import { useLanguage } from '../context/LanguageContext';
import { cacheData, readCachedData } from '../utils/mobile';

export default function ResultPage() {
  const { id } = useParams();
  const location = useLocation();
  const navigate = useNavigate();
  const { language, t } = useLanguage();

  const [scan, setScan] = useState(location.state?.initialScan || null);
  const [loading, setLoading] = useState(!location.state?.initialScan);
  const [error, setError] = useState('');
  const [activeTab, setActiveTab] = useState('overview');
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    setLoading(true);
    setError('');
    api
      .getScan(id, language)
      .then((data) => {
        setScan(data);
        cacheData(`scan_${id}`, data).catch(() => {});
      })
      .catch(async (err) => {
        const cached = await readCachedData(`scan_${id}`);
        if (cached?.data) {
          setScan(cached.data);
          setError(`Offline cached report (${String(cached.cachedAt || '').slice(0, 16).replace('T', ' ')}).`);
        } else {
          setError(err.message || 'Report not found');
        }
      })
      .finally(() => setLoading(false));
  }, [id, language]);

  const handleToggleSave = async () => {
    if (!scan) return;
    setSaving(true);
    try {
      const updated = await api.toggleSaveScan(scan.id, !scan.is_saved);
      setScan((prev) => ({ ...prev, is_saved: updated.is_saved }));
    } catch {
      // ignore
    } finally {
      setSaving(false);
    }
  };

  if (loading && !scan) {
    return (
      <div className="container section" style={{ maxWidth: 960 }}>
        <div className="card">
          <div className="skeleton" style={{ height: 32, width: '60%', marginBottom: 18 }} />
          <div className="grid-2">
            <div className="skeleton" style={{ height: 280 }} />
            <div style={{ display: 'grid', gap: 12 }}>
              <div className="skeleton" style={{ height: 48 }} />
              <div className="skeleton" style={{ height: 48 }} />
              <div className="skeleton" style={{ height: 80 }} />
            </div>
          </div>
        </div>
      </div>
    );
  }

  if (error && !scan) {
    return (
      <div className="container section" style={{ maxWidth: 720 }}>
        <div className="card" style={{ textAlign: 'center', padding: 40 }}>
          <AlertTriangle size={36} color="var(--color-danger)" style={{ margin: '0 auto 12px' }} />
          <h2 style={{ margin: '0 0 8px' }}>{error}</h2>
          <Link to="/scan" className="btn btn-primary" style={{ marginTop: 12 }}>
            {t('btnScanAnother')}
          </Link>
        </div>
      </div>
    );
  }

  if (!scan) return null;

  const isHealthy = scan.status === 'healthy';
  const isDiseased = scan.status === 'diseased';
  const isLowConf = scan.status === 'low_confidence';
  const isNotPlant = scan.status === 'not_plant';
  const confPct = scan.confidence_pct ?? Math.round((scan.confidence || 0) * 1000) / 10;
  const report = scan.report || {};

  const statusBadge = isHealthy
    ? { cls: 'badge-healthy', label: t('statusHealthy'), Icon: CheckCircle2 }
    : isDiseased
    ? { cls: 'badge-diseased', label: t('statusDiseased'), Icon: AlertTriangle }
    : isNotPlant
    ? { cls: 'badge-diseased', label: t('statusNotPlant'), Icon: ShieldAlert }
    : { cls: 'badge-warning', label: t('statusLowConf'), Icon: AlertTriangle };

  const StatusIcon = statusBadge.Icon;
  const progressCls = isHealthy
    ? 'progress-fill'
    : confPct >= 75
    ? 'progress-fill progress-fill-primary'
    : 'progress-fill progress-fill-warn';

  const severityLabel =
    scan.severity_level === 'mild'
      ? t('severityMild')
      : scan.severity_level === 'moderate'
      ? t('severityModerate')
      : scan.severity_level === 'severe'
      ? t('severitySevere')
      : null;

  return (
    <div className="container section" style={{ maxWidth: 1000 }}>
      <div
        className="no-print"
        style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'space-between', alignItems: 'center', gap: 10, marginBottom: 18 }}
      >
        <button type="button" className="btn btn-ghost btn-sm" onClick={() => navigate(-1)}>
          <ArrowLeft size={16} />
          <span>{t('lblBack')}</span>
        </button>

        <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8 }}>
          <button
            type="button"
            className={`btn btn-sm ${scan.is_saved ? 'btn-secondary' : 'btn-outline'}`}
            onClick={handleToggleSave}
            disabled={saving}
          >
            {scan.is_saved ? <BookmarkCheck size={16} /> : <Bookmark size={16} />}
            <span>{scan.is_saved ? t('btnSaved') : t('btnSaveReport')}</span>
          </button>

          <button
            type="button"
            className="btn btn-outline btn-sm"
            onClick={() => api.downloadPdfAuthenticated(scan.id).catch((e) => setError(e.message))}
          >
            <Download size={16} />
            <span>{t('btnDownloadPdf')}</span>
          </button>

          <button type="button" className="btn btn-outline btn-sm" onClick={() => window.print()}>
            <Printer size={16} />
            <span>{t('btnPrintPdf')}</span>
          </button>
        </div>
      </div>

      {/* HEADER CARD */}
      <div className="card" style={{ marginBottom: 20 }}>
        <div style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'space-between', alignItems: 'center', gap: 10, marginBottom: 18 }}>
          <div>
            <span style={{ fontSize: '0.82rem', color: 'var(--color-text-muted)', fontWeight: 600 }}>
              KRISHI DOCTOR • Report #{scan.id}{scan.model_version ? ` • ${scan.model_version}` : ''}
            </span>
            <h1 style={{ margin: '2px 0 0', fontSize: 'clamp(1.35rem, 3vw, 1.9rem)', color: 'var(--color-primary)' }}>
              {t('resultTitle')}
            </h1>
          </div>
          <span className={`badge ${statusBadge.cls}`} style={{ padding: '7px 14px', fontSize: '0.88rem' }}>
            <StatusIcon size={16} />
            <span>{statusBadge.label}</span>
          </span>
        </div>

        <div className="grid-2" style={{ alignItems: 'start' }}>
          <div
            style={{
              borderRadius: 'var(--radius-lg)',
              overflow: 'hidden',
              border: '1px solid var(--color-border)',
              background: '#0f172a',
              aspectRatio: '4 / 3',
            }}
          >
            <img
              src={resolveMediaUrl(scan.image_url)}
              alt="Uploaded crop leaf"
              style={{ width: '100%', height: '100%', objectFit: 'cover' }}
            />
          </div>

          <div style={{ display: 'grid', gap: 12 }}>
            {isNotPlant ? (
              <div className="alert alert-danger" style={{ flexDirection: 'column', gap: 10, padding: 18 }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: 8, fontSize: '1.15rem', fontWeight: 800 }}>
                  <ShieldAlert size={22} />
                  <span>{t('statusNotPlant')}</span>
                </div>
                <p style={{ margin: 0, lineHeight: 1.55 }}>{t('notPlantMsg')}</p>
                <Link to="/scan" className="btn btn-primary" style={{ alignSelf: 'flex-start', marginTop: 4 }}>
                  {t('btnScanAnother')}
                </Link>
              </div>
            ) : (
              <>
                <div style={{ background: 'var(--color-surface-alt)', padding: 14, borderRadius: 14 }}>
                  <div style={{ fontSize: '0.8rem', color: 'var(--color-text-muted)', fontWeight: 600 }}>
                    {t('resultCrop')}
                  </div>
                  <div style={{ fontSize: '1.22rem', fontWeight: 800, color: 'var(--color-primary)' }}>
                    {scan.crop_name || report.crop_name || '—'}
                  </div>
                </div>

                <div style={{ background: 'var(--color-surface-alt)', padding: 14, borderRadius: 14 }}>
                  <div style={{ fontSize: '0.8rem', color: 'var(--color-text-muted)', fontWeight: 600 }}>
                    {t('resultDisease')}
                  </div>
                  <div style={{ fontSize: '1.25rem', fontWeight: 800, color: isHealthy ? 'var(--color-primary)' : 'var(--color-text)' }}>
                    {isLowConf
                      ? t('statusLowConf')
                      : scan.disease_name || report.disease_name || '—'}
                  </div>
                  {report.category_label && (isHealthy || isDiseased) && (
                    <span className="badge badge-neutral" style={{ marginTop: 6 }}>
                      {t('resultCategory')}: {report.category_label}
                    </span>
                  )}
                </div>

                <div style={{ background: 'var(--color-surface-alt)', padding: 14, borderRadius: 14 }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 6 }}>
                    <span style={{ fontSize: '0.84rem', fontWeight: 700, color: 'var(--color-text-secondary)' }}>
                      {t('resultConfidence')}
                    </span>
                    <strong style={{ color: 'var(--color-primary)', fontSize: '1.05rem' }}>{confPct}%</strong>
                  </div>
                  <div className="progress-track">
                    <div className={progressCls} style={{ width: `${Math.min(100, confPct)}%` }} />
                  </div>
                </div>

                {isDiseased && scan.severity_estimate != null && severityLabel && (
                  <div style={{ background: 'var(--color-accent-soft)', padding: 14, borderRadius: 14, border: '1px solid #fde047' }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 4 }}>
                      <span style={{ fontSize: '0.84rem', fontWeight: 700, color: 'var(--color-accent-dark)' }}>
                        {t('resultSeverity')}
                      </span>
                      <strong style={{ color: 'var(--color-accent-dark)' }}>
                        {severityLabel} (~{scan.severity_estimate}%)
                      </strong>
                    </div>
                    <small style={{ color: '#713f12' }}>{t('severityNote')}</small>
                  </div>
                )}
              </>
            )}
          </div>
        </div>
      </div>

      {/* QUALITY NOTICES (BLUR / MULTI-LEAF) */}
      {!isNotPlant && (scan.quality_flags?.is_blurry || scan.quality_flags?.multi_leaf_detected) && (
        <div style={{ display: 'grid', gap: 10, marginBottom: 20 }}>
          {scan.quality_flags?.multi_leaf_detected && (
            <div className="alert alert-info">
              <Leaf size={18} style={{ flexShrink: 0 }} />
              <span>{t('lblMultiLeafNote')}</span>
            </div>
          )}
          {scan.quality_flags?.is_blurry && (
            <div className="alert alert-warning">
              <AlertTriangle size={18} style={{ flexShrink: 0 }} />
              <span>{t('lblBlurryNote')}</span>
            </div>
          )}
        </div>
      )}

      {/* SMART LEAF & BOTANICAL INTELLIGENCE (PHASE 3) */}
      {!isNotPlant && scan.leaf_intelligence && (
        <div className="card" style={{ marginBottom: 20 }}>
          <h2 style={{ margin: '0 0 12px', fontSize: '1.08rem', color: 'var(--color-primary)' }}>
            {language === 'en' ? 'Smart Crop & Leaf Condition' : 'स्मार्ट फसल और पत्ती स्थिति'}
          </h2>
          <div className="grid-3" style={{ gap: 10, marginBottom: 12 }}>
            <div style={{ background: 'var(--color-surface-alt)', padding: 11, borderRadius: 10 }}>
              <small style={{ color: 'var(--color-text-muted)' }}>{language === 'en' ? 'Botanical Species' : 'वनस्पति प्रजाति'}</small>
              <div><strong>{scan.leaf_intelligence.species_name || '—'}</strong></div>
            </div>
            <div style={{ background: 'var(--color-surface-alt)', padding: 11, borderRadius: 10 }}>
              <small style={{ color: 'var(--color-text-muted)' }}>{language === 'en' ? 'Plant Family' : 'पौधा कुल'}</small>
              <div><strong>{scan.leaf_intelligence.plant_family || '—'}</strong></div>
            </div>
            <div style={{ background: 'var(--color-surface-alt)', padding: 11, borderRadius: 10 }}>
              <small style={{ color: 'var(--color-text-muted)' }}>{language === 'en' ? 'Leaf Condition' : 'पत्ती की स्थिति'}</small>
              <div><strong>{scan.leaf_intelligence.leaf_condition}</strong></div>
            </div>
          </div>

          {scan.leaf_intelligence.visible_abnormalities?.length > 0 && (
            <div style={{ marginBottom: 10 }}>
              <strong style={{ fontSize: '0.88rem', color: 'var(--color-primary)' }}>
                {language === 'en' ? 'Visible Abnormalities' : 'दिखाई देने वाली असामान्यताएं'}
              </strong>
              <ul style={{ margin: '4px 0 0', paddingLeft: 18, fontSize: '0.9rem' }}>
                {scan.leaf_intelligence.visible_abnormalities.map((ab, i) => <li key={i}>{ab}</li>)}
              </ul>
            </div>
          )}

          {scan.leaf_intelligence.nutrient_deficiency_hints?.length > 0 && (
            <div className="alert alert-info" style={{ flexDirection: 'column', gap: 6, marginTop: 8 }}>
              <strong style={{ fontSize: '0.88rem' }}>
                {language === 'en' ? 'Visual Nutrient-Deficiency Screening Hints' : 'पोषक तत्व कमी के दृश्य संकेत'}
              </strong>
              <ul style={{ margin: 0, paddingLeft: 18, fontSize: '0.86rem' }}>
                {scan.leaf_intelligence.nutrient_deficiency_hints.map((nh, i) => <li key={i}>{nh}</li>)}
              </ul>
              <small>{scan.leaf_intelligence.nutrient_disclaimer}</small>
            </div>
          )}
        </div>
      )}

      {/* UNSUPPORTED / LOW CONFIDENCE WARNINGS */}
      {isLowConf && (
        <div className="alert alert-warning" style={{ marginBottom: 20 }}>
          <AlertTriangle size={20} style={{ flexShrink: 0 }} />
          <div>
            <strong>{t('statusLowConf')}</strong>
            <p style={{ margin: '6px 0 0' }}>{t('lowConfMsg')}</p>
            <Link to="/scan" className="btn btn-primary btn-sm" style={{ marginTop: 12 }}>
              {t('btnScanAnother')}
            </Link>
          </div>
        </div>
      )}

      {/* TOP-3 MODEL CANDIDATES */}
      {!isNotPlant && scan.top_predictions?.length > 0 && (
        <div className="card" style={{ marginBottom: 20 }}>
          <h2 style={{ margin: '0 0 14px', fontSize: '1.08rem', color: 'var(--color-primary)' }}>
            {t('lblTopCandidates')}
          </h2>
          <div style={{ display: 'grid', gap: 12 }}>
            {scan.top_predictions.map((item, idx) => (
              <div key={item.class_key}>
                <div style={{ display: 'flex', justifyContent: 'space-between', gap: 8, marginBottom: 5, fontSize: '0.9rem' }}>
                  <span>
                    <strong>#{idx + 1}</strong>{' '}
                    {item.crop_name ? `${item.crop_name} — ` : ''}
                    {item.disease_name || item.class_key.replace(/_/g, ' ')}
                  </span>
                  <strong>{item.confidence_pct}%</strong>
                </div>
                <div className="progress-track">
                  <div
                    className={idx === 0 ? 'progress-fill progress-fill-primary' : 'progress-fill'}
                    style={{ width: `${Math.min(100, item.confidence_pct)}%`, opacity: idx === 0 ? 1 : 0.65 }}
                  />
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* WEATHER RISK PANEL */}
      {scan.weather && scan.risk_level && (
        <div className="card" style={{ marginBottom: 20 }}>
          <div style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'space-between', alignItems: 'center', gap: 10, marginBottom: 12 }}>
            <h2 style={{ margin: 0, fontSize: '1.1rem', color: 'var(--color-primary)', display: 'flex', alignItems: 'center', gap: 8 }}>
              <CloudRain size={20} />
              <span>{t('lblWeatherRisk')}</span>
            </h2>
            <span
              className={`badge ${
                scan.risk_level === 'High'
                  ? 'badge-diseased'
                  : scan.risk_level === 'Moderate'
                  ? 'badge-warning'
                  : 'badge-healthy'
              }`}
            >
              {scan.risk_level} Risk • {scan.location_name}
            </span>
          </div>

          <p style={{ margin: '0 0 10px', fontSize: '0.92rem', color: 'var(--color-text-secondary)' }}>
            {scan.weather.temperature}°C • {t('weatherHumidity')} {scan.weather.humidity}% • {t('weatherRain')} {scan.weather.rain} mm
          </p>

          {scan.risk_reasons?.length > 0 && (
            <ul style={{ margin: '0 0 12px', paddingLeft: 18, fontSize: '0.92rem' }}>
              {scan.risk_reasons.map((r, i) => (
                <li key={i} style={{ marginBottom: 4 }}>{r}</li>
              ))}
            </ul>
          )}

          {report.weather_action_plan?.length > 0 && (
            <div style={{ marginTop: 12 }}>
              <h3 style={{ margin: '0 0 8px', fontSize: '0.98rem', color: 'var(--color-primary)' }}>
                {t('lblActionPlan')}
              </h3>
              <div style={{ display: 'grid', gap: 8 }}>
                {report.weather_action_plan.map((item, i) => (
                  <div key={i} className="alert alert-info" style={{ padding: '10px 14px', fontSize: '0.9rem' }}>
                    {item}
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}

      {/* DETAILED GUIDANCE TABS (ONLY WHEN SUPPORTED & CONFIDENT) */}
      {(isHealthy || isDiseased) && (
        <div className="card" style={{ marginBottom: 20 }}>
          <div className="tabs no-print" role="tablist">
            {[
              { id: 'overview', label: t('tabOverview'), Icon: Leaf },
              { id: 'organic', label: t('tabOrganic'), Icon: Sprout },
              { id: 'chemical', label: t('tabChemical'), Icon: ShieldAlert },
              { id: 'care', label: t('tabCare'), Icon: Droplets },
              { id: 'prevention', label: t('tabPrevention'), Icon: Sparkles },
            ].map((tab) => (
              <button
                key={tab.id}
                type="button"
                role="tab"
                aria-selected={activeTab === tab.id}
                className={`tab-btn${activeTab === tab.id ? ' active' : ''}`}
                onClick={() => setActiveTab(tab.id)}
              >
                {tab.label}
              </button>
            ))}
          </div>

          {(activeTab === 'overview' || typeof window === 'undefined') && (
            <div>
              {report.summary && (
                <div style={{ marginBottom: 18 }}>
                  <h3 style={{ margin: '0 0 6px', color: 'var(--color-primary)' }}>{t('lblSummary')}</h3>
                  <p style={{ margin: 0, color: 'var(--color-text)' }}>{report.summary}</p>
                </div>
              )}
              {report.symptoms?.length > 0 && (
                <div style={{ marginBottom: 18 }}>
                  <h3 style={{ margin: '0 0 8px', color: 'var(--color-primary)' }}>{t('lblSymptoms')}</h3>
                  <ul style={{ margin: 0, paddingLeft: 20, display: 'grid', gap: 6 }}>
                    {report.symptoms.map((s, i) => <li key={i}>{s}</li>)}
                  </ul>
                </div>
              )}
              {report.causes?.length > 0 && (
                <div>
                  <h3 style={{ margin: '0 0 8px', color: 'var(--color-primary)' }}>{t('lblCauses')}</h3>
                  <ul style={{ margin: 0, paddingLeft: 20, display: 'grid', gap: 6 }}>
                    {report.causes.map((c, i) => <li key={i}>{c}</li>)}
                  </ul>
                </div>
              )}
            </div>
          )}

          {activeTab === 'organic' && (
            <div>
              <h3 style={{ margin: '0 0 10px', color: 'var(--color-primary)' }}>{t('lblOrganic')}</h3>
              <ul style={{ margin: 0, paddingLeft: 20, display: 'grid', gap: 8 }}>
                {(report.organic_treatments || []).map((item, i) => <li key={i}>{item}</li>)}
              </ul>
            </div>
          )}

          {activeTab === 'chemical' && (
            <div>
              <div className="alert alert-warning" style={{ marginBottom: 14 }}>
                <AlertTriangle size={18} style={{ flexShrink: 0 }} />
                <span>{report.disclaimer || t('defaultDisclaimer')}</span>
              </div>
              {report.active_ingredients?.length > 0 && (
                <div style={{ marginBottom: 16, background: 'var(--color-surface-alt)', padding: 14, borderRadius: 12 }}>
                  <h4 style={{ margin: '0 0 8px', fontSize: '0.9rem', color: 'var(--color-primary)' }}>
                    {t('lblActiveIngredients')}
                  </h4>
                  <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6 }}>
                    {report.active_ingredients.map((ing, i) => (
                      <span key={i} className="badge badge-neutral">{ing}</span>
                    ))}
                  </div>
                </div>
              )}
              <h3 style={{ margin: '0 0 10px', color: 'var(--color-primary)' }}>{t('lblChemical')}</h3>
              <ul style={{ margin: 0, paddingLeft: 20, display: 'grid', gap: 8 }}>
                {(report.chemical_treatments || []).map((item, i) => <li key={i}>{item}</li>)}
              </ul>
            </div>
          )}

          {activeTab === 'care' && (
            <div className="grid-2">
              <div>
                <h3 style={{ margin: '0 0 10px', color: 'var(--color-primary)', display: 'flex', alignItems: 'center', gap: 6 }}>
                  <Droplets size={18} />
                  <span>{t('lblIrrigation')}</span>
                </h3>
                <ul style={{ margin: 0, paddingLeft: 20, display: 'grid', gap: 8 }}>
                  {(report.irrigation || []).map((item, i) => <li key={i}>{item}</li>)}
                </ul>
              </div>
              <div>
                <h3 style={{ margin: '0 0 10px', color: 'var(--color-primary)' }}>{t('lblFollowUp')}</h3>
                <ul style={{ margin: 0, paddingLeft: 20, display: 'grid', gap: 8 }}>
                  {(report.follow_up || []).map((item, i) => <li key={i}>{item}</li>)}
                </ul>
              </div>
            </div>
          )}

          {activeTab === 'prevention' && (
            <div className="grid-2">
              <div>
                <h3 style={{ margin: '0 0 10px', color: 'var(--color-primary)' }}>{t('lblPrevention')}</h3>
                <ul style={{ margin: 0, paddingLeft: 20, display: 'grid', gap: 8 }}>
                  {(report.prevention || []).map((item, i) => <li key={i}>{item}</li>)}
                </ul>
              </div>
              <div>
                <h3 style={{ margin: '0 0 10px', color: 'var(--color-primary)' }}>{t('lblPrecautions')}</h3>
                <ul style={{ margin: 0, paddingLeft: 20, display: 'grid', gap: 8 }}>
                  {(report.precautions || []).map((item, i) => <li key={i}>{item}</li>)}
                </ul>
              </div>
            </div>
          )}
        </div>
      )}

      {/* DISCLAIMER */}
      <div className="alert alert-warning" style={{ marginBottom: 20 }}>
        <ShieldAlert size={20} style={{ flexShrink: 0 }} />
        <div>
          <strong>{t('disclaimerLabel')}:</strong> {report.disclaimer || t('defaultDisclaimer')}
        </div>
      </div>

      {/* NEXT ACTIONS */}
      <div className="no-print" style={{ display: 'flex', flexWrap: 'wrap', gap: 12 }}>
        <Link
          to="/assistant"
          state={{
            contextDisease: scan.prediction_key,
            contextCrop: scan.crop_name,
            prompt: `${scan.crop_name || ''} ${scan.disease_name || ''} — कृपया आसान भाषा में बचाव और सही देखभाल बताएं।`,
          }}
          className="btn btn-primary"
        >
          <MessageSquare size={18} />
          <span>{t('btnAskAssistant')}</span>
        </Link>
        <Link to="/scan" className="btn btn-outline">
          {t('btnScanAnother')}
        </Link>
      </div>
    </div>
  );
}
