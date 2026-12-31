import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { AlertTriangle, CheckCircle2, Cpu, Database, ExternalLink, Layers, ShieldCheck } from 'lucide-react';
import { api } from '../services/api';
import { useLanguage } from '../context/LanguageContext';

export default function TransparencyPage() {
  const { language } = useLanguage();
  const hi = language !== 'en';
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    api
      .modelTransparency()
      .then(setData)
      .catch((err) => setError(err.message || 'Could not load transparency report.'))
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <div className="container section">
        <div className="skeleton" style={{ height: 42, width: '55%', marginBottom: 18 }} />
        <div className="skeleton" style={{ height: 220, marginBottom: 16 }} />
        <div className="skeleton" style={{ height: 280 }} />
      </div>
    );
  }

  if (error || !data) {
    return (
      <div className="container section">
        <div className="alert alert-danger">{error || 'No transparency data available.'}</div>
      </div>
    );
  }

  const s = data.summary || {};
  const m = data.active_model || {};
  const metrics = data.class_metrics || [];
  const datasets = data.datasets || [];

  return (
    <div className="container section">
      <div className="section-header" style={{ marginBottom: 24 }}>
        <span className="section-eyebrow">
          <ShieldCheck size={14} /> {hi ? 'मॉडल पारदर्शिता डैशबोर्ड' : 'AI Model Transparency'}
        </span>
        <h1 className="section-title">
          {hi ? 'AI मॉडल प्रदर्शन और डेटा स्रोत' : 'Model Transparency Dashboard'}
        </h1>
        <p className="section-subtitle">
          {hi
            ? 'केवल वास्तव में प्रशिक्षित (Trained) फसलें और सत्यापित मेट्रिक्स — कोई बढ़ा-चढ़ाकर या नकली दावा नहीं।'
            : 'Honest separation of TRAINED vs IN TESTING vs COMING SOON crops, exact measured validation metrics, and dataset licenses.'}
        </p>
      </div>

      {/* STATUS COUNTERS */}
      <div className="grid-4" style={{ marginBottom: 20 }}>
        <div className="card" style={{ borderColor: '#bbf7d0', background: '#f0fdf4' }}>
          <div style={{ fontSize: '0.8rem', fontWeight: 700, color: '#166534' }}>TRAINED {hi ? 'फसलें' : 'CROPS'}</div>
          <div style={{ fontSize: '2rem', fontWeight: 800, color: 'var(--color-primary)' }}>{s.trained_crops}</div>
          <div style={{ fontSize: '0.82rem', color: 'var(--color-text-secondary)' }}>
            {s.total_ai_classes || s.trained_disease_classes} {hi ? 'कुल लाइव AI वर्ग' : 'live AI classes'}
          </div>
        </div>
        <div className="card" style={{ borderColor: '#fde68a', background: '#fffbeb' }}>
          <div style={{ fontSize: '0.8rem', fontWeight: 700, color: '#92400e' }}>IN TESTING</div>
          <div style={{ fontSize: '2rem', fontWeight: 800, color: '#b45309' }}>{s.in_testing_crops}</div>
          <div style={{ fontSize: '0.82rem', color: 'var(--color-text-secondary)' }}>
            {hi ? 'फील्ड टेस्ट जारी' : 'In field validation'}
          </div>
        </div>
        <div className="card">
          <div style={{ fontSize: '0.8rem', fontWeight: 700, color: 'var(--color-text-muted)' }}>COMING SOON</div>
          <div style={{ fontSize: '2rem', fontWeight: 800, color: 'var(--color-text)' }}>{s.coming_soon_crops}</div>
          <div style={{ fontSize: '0.82rem', color: 'var(--color-text-secondary)' }}>
            {hi ? 'कैटलॉग में योजनाबद्ध' : 'Cataloged, not trained'}
          </div>
        </div>
        <div className="card">
          <div style={{ fontSize: '0.8rem', fontWeight: 700, color: 'var(--color-text-muted)' }}>
            {hi ? 'सत्यापित जांच फोटो' : 'VERIFIED VAL IMAGES'}
          </div>
          <div style={{ fontSize: '2rem', fontWeight: 800, color: 'var(--color-primary)' }}>{s.verified_val_images?.toLocaleString()}</div>
          <div style={{ fontSize: '0.82rem', color: 'var(--color-text-secondary)' }}>
            {hi ? 'फ़ील्ड टेस्ट:' : 'Field test:'} {s.verified_field_test_images || 0}
          </div>
        </div>
      </div>

      {/* ALL LIVE INT8 ONNX MODELS */}
      {Array.isArray(data.live_models) && data.live_models.length > 0 && (
        <div className="card" style={{ marginBottom: 20 }}>
          <h2 style={{ margin: '0 0 12px', display: 'flex', alignItems: 'center', gap: 8, fontSize: '1.12rem', color: 'var(--color-primary)' }}>
            <Cpu size={18} /> {hi ? `सभी ${data.live_models.length} लाइव INT8 ONNX मॉडल (${s.total_ai_classes} वर्ग)` : `All ${data.live_models.length} Live INT8 ONNX Models (${s.total_ai_classes} Classes)`}
          </h2>
          <div className="table-scroll">
            <table className="data-table">
              <thead>
                <tr>
                  <th>Model Version</th>
                  <th>Classes</th>
                  <th>Val Top-1</th>
                  <th>Macro F1</th>
                  <th>Field Test</th>
                  <th>Size</th>
                  <th>License</th>
                </tr>
              </thead>
              <tbody>
                {data.live_models.map((lm) => (
                  <tr key={lm.version_tag}>
                    <td style={{ fontFamily: 'monospace', fontSize: '0.8rem' }}><strong>{lm.version_tag}</strong></td>
                    <td>{lm.num_classes}</td>
                    <td>{lm.val_accuracy_pct != null ? `${lm.val_accuracy_pct}%` : '—'}</td>
                    <td>{lm.macro_f1_pct != null ? `${lm.macro_f1_pct}%` : '—'}</td>
                    <td>
                      {lm.field_test_accuracy_pct != null ? (
                        <div>
                          <span className={`badge ${lm.field_test_accuracy_pct >= 60 ? 'badge-healthy' : 'badge-warning'}`}>
                            {lm.field_test_accuracy_pct}%
                          </span>
                          {lm.field_test_note && (
                            <div style={{ fontSize: '0.68rem', color: 'var(--color-text-muted)', marginTop: 3, maxWidth: 190, lineHeight: 1.25 }}>
                              {lm.field_test_note}
                            </div>
                          )}
                        </div>
                      ) : (
                        <span className="badge badge-neutral">{hi ? 'शेष' : 'Pending'}</span>
                      )}
                    </td>
                    <td>{lm.artifact_size_mb} MB</td>
                    <td><span className="badge badge-healthy">{lm.license}</span></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* ACTIVE MODEL CARD */}
      <div className="card" style={{ marginBottom: 20 }}>
        <div style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'space-between', alignItems: 'center', gap: 10, marginBottom: 14 }}>
          <h2 style={{ margin: 0, display: 'flex', alignItems: 'center', gap: 8, fontSize: '1.15rem', color: 'var(--color-primary)' }}>
            <Cpu size={19} /> {m.version_tag}
          </h2>
          <span className="badge badge-healthy">ACTIVE</span>
        </div>

        <div className="grid-4" style={{ gap: 12, marginBottom: 14 }}>
          <div style={{ background: 'var(--color-surface-alt)', padding: 12, borderRadius: 12 }}>
            <small style={{ color: 'var(--color-text-muted)' }}>{hi ? 'आर्किटेक्चर' : 'Architecture'}</small>
            <div><strong>{m.architecture}</strong></div>
          </div>
          <div style={{ background: 'var(--color-surface-alt)', padding: 12, borderRadius: 12 }}>
            <small style={{ color: 'var(--color-text-muted)' }}>{hi ? 'वैलिडेशन सटीकता' : 'Val Top-1 Acc'}</small>
            <div><strong>{m.val_accuracy}%</strong></div>
          </div>
          <div style={{ background: 'var(--color-surface-alt)', padding: 12, borderRadius: 12 }}>
            <small style={{ color: 'var(--color-text-muted)' }}>Macro F1</small>
            <div><strong>{m.macro_f1}%</strong></div>
          </div>
          <div style={{ background: 'var(--color-surface-alt)', padding: 12, borderRadius: 12 }}>
            <small style={{ color: 'var(--color-text-muted)' }}>{hi ? 'आकार / तारीख' : 'Size / Evaluated'}</small>
            <div><strong>{m.artifact_size_mb} MB</strong> <small>• {m.trained_at}</small></div>
          </div>
        </div>

        {m.limitations && (
          <div className="alert alert-warning" style={{ alignItems: 'flex-start' }}>
            <AlertTriangle size={18} style={{ flexShrink: 0, marginTop: 2 }} />
            <div>
              <strong>{hi ? 'ज्ञात सीमाएं (Known Limitations)' : 'Known Limitations'}</strong>
              <p style={{ margin: '4px 0 0', fontSize: '0.88rem' }}>{m.limitations}</p>
            </div>
          </div>
        )}
      </div>

      {/* PER-CLASS METRICS TABLE */}
      <div className="card" style={{ marginBottom: 20 }}>
        <h2 style={{ margin: '0 0 12px', display: 'flex', alignItems: 'center', gap: 8, fontSize: '1.12rem', color: 'var(--color-primary)' }}>
          <Layers size={18} /> {hi ? 'प्रत्येक वर्ग का मापा गया प्रदर्शन (15 Trained Classes)' : 'Measured Per-Class Performance (15 Trained Classes)'}
        </h2>
        <div className="table-scroll">
          <table className="data-table">
            <thead>
              <tr>
                <th>Class Key</th>
                <th>Split</th>
                <th>Images</th>
                <th>Precision</th>
                <th>Recall</th>
                <th>F1-Score</th>
              </tr>
            </thead>
            <tbody>
              {metrics.map((row) => (
                <tr key={row.class_key}>
                  <td style={{ fontFamily: 'monospace', fontSize: '0.82rem' }}>{row.class_key}</td>
                  <td><span className="badge badge-neutral">{row.split}</span></td>
                  <td>{row.support}</td>
                  <td>{row.precision_pct.toFixed(1)}%</td>
                  <td>{row.recall_pct.toFixed(1)}%</td>
                  <td>
                    <strong style={{ color: row.f1_pct < 82 ? '#b45309' : 'var(--color-primary)' }}>
                      {row.f1_pct.toFixed(1)}%
                    </strong>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* DATASETS & LICENSES */}
      <div className="card" style={{ marginBottom: 20 }}>
        <h2 style={{ margin: '0 0 12px', display: 'flex', alignItems: 'center', gap: 8, fontSize: '1.12rem', color: 'var(--color-primary)' }}>
          <Database size={18} /> {hi ? 'आधिकारिक डेटासेट स्रोत और लाइसेंस' : 'Dataset Sources & License Attribution'}
        </h2>
        <div style={{ display: 'grid', gap: 12 }}>
          {datasets.map((ds) => (
            <div key={ds.dataset_key} style={{ border: '1px solid var(--color-border)', borderRadius: 12, padding: 14 }}>
              <div style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'space-between', alignItems: 'center', gap: 8, marginBottom: 6 }}>
                <strong style={{ color: 'var(--color-primary)' }}>{ds.name}</strong>
                <span className={`badge ${ds.commercial_allowed ? 'badge-healthy' : 'badge-warning'}`}>
                  {ds.commercial_allowed ? (hi ? 'वाणिज्यिक सुरक्षित / Open' : 'Commercial-Friendly') : (hi ? 'शोध/लाइसेंस जांच आवश्यक' : 'Verify Commercial Rights')}
                </span>
              </div>
              <div style={{ fontSize: '0.88rem', color: 'var(--color-text-secondary)', marginBottom: 4 }}>{ds.focus}</div>
              <div style={{ fontSize: '0.8rem', color: 'var(--color-text-muted)', marginBottom: 8 }}>
                <strong>License:</strong> {ds.license_name} {ds.approx_scale ? `• ${ds.approx_scale}` : ''}
              </div>
              <a href={ds.official_url} target="_blank" rel="noopener noreferrer" className="btn btn-outline btn-sm">
                <span>{hi ? 'आधिकारिक स्रोत' : 'Official Source'}</span>
                <ExternalLink size={13} />
              </a>
            </div>
          ))}
        </div>
      </div>

      <div className="card" style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'space-between', alignItems: 'center', gap: 12 }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 8, fontSize: '0.9rem', color: 'var(--color-text-secondary)' }}>
          <CheckCircle2 size={18} color="var(--color-primary)" />
          <span>{data.storage?.note}</span>
        </div>
        <Link to="/crops" className="btn btn-primary btn-sm">
          {hi ? 'वैश्विक फसल निर्देशिका देखें' : 'Browse Global Crop Directory'}
        </Link>
      </div>
    </div>
  );
}
