import { useEffect, useState } from 'react';
import { Link, useNavigate, useSearchParams } from 'react-router-dom';
import { AlertTriangle, ArrowLeft, CheckCircle2, Eye, GitCompare } from 'lucide-react';
import { api, resolveMediaUrl } from '../services/api';
import { useLanguage } from '../context/LanguageContext';

export default function ComparePage() {
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();
  const { language, t } = useLanguage();

  const aId = searchParams.get('a');
  const bId = searchParams.get('b');

  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    if (!aId || !bId) {
      setError('Select two scans from your Dashboard to compare.');
      setLoading(false);
      return;
    }
    setLoading(true);
    setError('');
    api
      .compareScans(aId, bId, language)
      .then((res) => setData(res))
      .catch((err) => setError(err.message || 'Could not load comparison.'))
      .finally(() => setLoading(false));
  }, [aId, bId, language]);

  const renderColumn = (scan) => {
    const isHealthy = scan.status === 'healthy';
    const isDiseased = scan.status === 'diseased';
    return (
      <div className="card" key={scan.id}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 8, marginBottom: 12 }}>
          <strong style={{ color: 'var(--color-primary)' }}>Report #{scan.id}</strong>
          <span className={`badge ${isHealthy ? 'badge-healthy' : isDiseased ? 'badge-diseased' : 'badge-warning'}`}>
            {isHealthy ? <CheckCircle2 size={14} /> : <AlertTriangle size={14} />}
            <span>
              {isHealthy
                ? t('statusHealthy')
                : isDiseased
                ? t('statusDiseased')
                : scan.status === 'not_plant'
                ? t('statusNotPlant')
                : t('statusLowConf')}
            </span>
          </span>
        </div>

        <div style={{ borderRadius: 14, overflow: 'hidden', border: '1px solid var(--color-border)', aspectRatio: '4 / 3', marginBottom: 14, background: '#0f172a' }}>
          <img
            src={resolveMediaUrl(scan.image_url)}
            alt={scan.crop_name || 'Scan'}
            style={{ width: '100%', height: '100%', objectFit: 'cover' }}
          />
        </div>

        <div style={{ display: 'grid', gap: 10 }}>
          <div style={{ background: 'var(--color-surface-alt)', padding: 11, borderRadius: 10 }}>
            <div style={{ fontSize: '0.78rem', color: 'var(--color-text-muted)' }}>{t('resultCrop')}</div>
            <strong>{scan.crop_name || '—'}</strong>
          </div>
          <div style={{ background: 'var(--color-surface-alt)', padding: 11, borderRadius: 10 }}>
            <div style={{ fontSize: '0.78rem', color: 'var(--color-text-muted)' }}>{t('resultDisease')}</div>
            <strong>{scan.disease_name || scan.status}</strong>
          </div>
          <div style={{ background: 'var(--color-surface-alt)', padding: 11, borderRadius: 10 }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 5 }}>
              <span style={{ fontSize: '0.78rem', color: 'var(--color-text-muted)' }}>{t('resultConfidence')}</span>
              <strong>{scan.confidence_pct}%</strong>
            </div>
            <div className="progress-track">
              <div
                className={isHealthy ? 'progress-fill' : 'progress-fill progress-fill-primary'}
                style={{ width: `${Math.min(100, scan.confidence_pct)}%` }}
              />
            </div>
          </div>
          <div style={{ background: 'var(--color-surface-alt)', padding: 11, borderRadius: 10 }}>
            <div style={{ fontSize: '0.78rem', color: 'var(--color-text-muted)' }}>{t('resultSeverity')}</div>
            <strong>
              {scan.severity_estimate != null ? `${scan.severity_level} (~${scan.severity_estimate}%)` : '—'}
            </strong>
          </div>
          <div style={{ background: 'var(--color-surface-alt)', padding: 11, borderRadius: 10 }}>
            <div style={{ fontSize: '0.78rem', color: 'var(--color-text-muted)' }}>{t('lblWeatherRisk')}</div>
            <strong>{scan.risk_level ? `${scan.risk_level} (${scan.location_name || ''})` : '—'}</strong>
          </div>
        </div>

        <Link to={`/results/${scan.id}`} className="btn btn-outline btn-block" style={{ marginTop: 14 }}>
          <Eye size={16} />
          <span>{t('viewReport')}</span>
        </Link>
      </div>
    );
  };

  return (
    <div className="container section" style={{ maxWidth: 1040 }}>
      <div style={{ marginBottom: 18 }}>
        <button type="button" className="btn btn-ghost btn-sm" onClick={() => navigate('/dashboard')}>
          <ArrowLeft size={16} />
          <span>{t('navDashboard')}</span>
        </button>
      </div>

      <div className="section-header" style={{ marginBottom: 24 }}>
        <span className="section-eyebrow">
          <GitCompare size={15} />
          {t('compareTitle')}
        </span>
        <h1 className="section-title">{t('compareTitle')}</h1>
        <p className="section-subtitle">{t('compareSubtitle')}</p>
      </div>

      {loading && (
        <div className="grid-2">
          <div className="skeleton" style={{ height: 420 }} />
          <div className="skeleton" style={{ height: 420 }} />
        </div>
      )}

      {error && (
        <div className="alert alert-danger">
          <AlertTriangle size={18} />
          <span>{error}</span>
        </div>
      )}

      {!loading && data && (
        <div className="grid-2">
          {renderColumn(data.a)}
          {renderColumn(data.b)}
        </div>
      )}
    </div>
  );
}
