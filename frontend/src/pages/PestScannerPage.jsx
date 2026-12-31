import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { AlertTriangle, BookOpen, Bug, Camera, CheckCircle2, Info, Search, ShieldAlert } from 'lucide-react';
import { api, resolveMediaUrl } from '../services/api';
import { useLanguage } from '../context/LanguageContext';

export default function PestScannerPage() {
  const { language } = useLanguage();
  const hi = language !== 'en';

  const [statusInfo, setStatusInfo] = useState(null);
  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState('');
  const [scanning, setScanning] = useState(false);
  const [result, setResult] = useState(null);
  const [history, setHistory] = useState([]);
  const [error, setError] = useState('');

  useEffect(() => {
    api.pestModelStatus().then(setStatusInfo).catch(() => {});
    api.listPestScans().then((r) => setHistory(r.scans || [])).catch(() => {});
  }, []);

  const handleFile = (selected) => {
    setError('');
    setResult(null);
    if (!selected) return;
    if (preview) URL.revokeObjectURL(preview);
    setFile(selected);
    setPreview(URL.createObjectURL(selected));
  };

  const handleScan = async () => {
    if (!file) return;
    setScanning(true);
    setError('');
    try {
      const fd = new FormData();
      fd.append('file', file);
      const res = await api.scanPest(fd);
      setResult(res);
      api.listPestScans().then((r) => setHistory(r.scans || [])).catch(() => {});
    } catch (err) {
      setError(err.message || (hi ? 'स्कैन विफल रहा।' : 'Pest scan failed.'));
    } finally {
      setScanning(false);
    }
  };

  return (
    <div className="container section" style={{ maxWidth: 920 }}>
      <div className="section-header" style={{ marginBottom: 20 }}>
        <span className="section-eyebrow">
          <Bug size={14} /> {hi ? 'AI कीट पहचान (Wave 3)' : 'Wave 3 • AI Pest Scanner'}
        </span>
        <h1 className="section-title">
          {hi ? 'कीट और नुकसान स्कैनर' : 'Agricultural Pest Scanner'}
        </h1>
        <p className="section-subtitle">
          {hi
            ? 'Wave 3 AI कीट क्लासिफायर (CC BY 4.0) अब 7 प्रमुख कृषि कीटों (माहू, सुंडी, इल्ली, फल मक्खी, लाल मकड़ी, थ्रिप्स, सफ़ेद मक्खी) की पहचान के लिए LIVE है। YOLO बॉक्स डिटेक्टर अभी COMING SOON है।'
            : 'Wave 3 INT8 ONNX classifier (CC BY 4.0) is LIVE for 7 major crop pests (aphids, bollworms, caterpillars, fruit flies, spider mites, thrips, whiteflies). YOLO bounding-box detection remains COMING SOON.'}
        </p>
      </div>

      <div className="alert alert-warning" style={{ marginBottom: 14, alignItems: 'flex-start' }}>
        <AlertTriangle size={18} style={{ flexShrink: 0, marginTop: 2 }} />
        <div style={{ fontSize: '0.88rem', lineHeight: 1.45 }}>
          <strong>{hi ? 'महत्वपूर्ण: कीट की बिल्कुल पास से (Close-up Macro) फोटो लें!' : 'Important: Upload a Close-Up Macro Photo of the Insect!'}</strong>
          <div style={{ marginTop: 3 }}>
            {hi
              ? 'यह मॉडल कीट के पास से लिए गए क्लोज़-अप पर बना है। दूर से ली गई पत्ती की फोटो पर थ्रिप्स/मकड़ी/सफ़ेद मक्खी मिस हो सकते हैं (असली भारतीय फ़ील्ड टेस्ट DigiGreen, n=127: कुल 28.35% • माहू/Aphids 76.1%)।'
              : 'Trained on insect macro close-ups. Wide leaf photos miss thrips, spider mites, and whiteflies (verified DigiGreen Indian field_test, n=127: overall 28.35% • Aphids 76.1%).'}
          </div>
        </div>
      </div>

      {statusInfo && (
        <div className="alert alert-info" style={{ marginBottom: 18 }}>
          <Info size={18} style={{ flexShrink: 0 }} />
          <div style={{ fontSize: '0.88rem' }}>
            <strong>{hi ? 'मॉडल स्थिति:' : 'Model Status:'}</strong>{' '}
            <span>
              Multi-Pest Classifier ({statusInfo.pest_classifier_version || 'pending'}):{' '}
              <strong>{statusInfo.pest_classifier_ready ? `READY (${statusInfo.pest_classifier_classes?.length || 0} pests)` : 'COMING SOON'}</strong> •{' '}
              Disease/Damage ({statusInfo.damage_model_version}): <strong>READY</strong> •{' '}
              YOLO Pest Detector: <strong>{statusInfo.pest_yolo_detector_ready ? 'READY' : 'COMING SOON'}</strong>
            </span>
          </div>
        </div>
      )}

      <div className="card" style={{ marginBottom: 20 }}>
        <div className="field">
          <label htmlFor="pest-file">{hi ? 'फसल या कीट की फोटो चुनें (JPG, PNG, WEBP)' : 'Upload crop or pest photo (JPG, PNG, WEBP)'}</label>
          <input id="pest-file" type="file" accept="image/jpeg,image/png,image/webp" className="input" onChange={(e) => handleFile(e.target.files?.[0])} />
        </div>

        {preview && (
          <div className="preview-wrap" style={{ marginBottom: 14 }}>
            <img src={preview} alt="Pest preview" />
          </div>
        )}

        {error && <div className="alert alert-danger" style={{ marginBottom: 12 }}>{error}</div>}

        <div style={{ display: 'flex', flexWrap: 'wrap', gap: 10 }}>
          <button type="button" className="btn btn-primary" disabled={!file || scanning} onClick={handleScan}>
            <Camera size={17} />
            <span>{scanning ? (hi ? 'जांच रहे हैं...' : 'Analyzing...') : (hi ? 'कीट जांच करें' : 'Scan for Pest')}</span>
          </button>
          <Link to="/pest-library" className="btn btn-outline">
            <BookOpen size={17} />
            <span>{hi ? 'कीट जानकारी पुस्तकालय' : 'Pest Library'}</span>
          </Link>
        </div>
      </div>

      {result && (
        <div className="card" style={{ marginBottom: 20 }}>
          <div className={`alert ${result.status === 'not_plant' ? 'alert-danger' : (result.status === 'detected_pest' || result.status === 'detected_damage') ? 'alert-info' : 'alert-warning'}`}>
            {result.status === 'not_plant' ? <ShieldAlert size={20} /> : (result.status === 'detected_pest' || result.status === 'detected_damage') ? <CheckCircle2 size={20} /> : <AlertTriangle size={20} />}
            <div>
              <strong>
                {result.status === 'not_plant'
                  ? (hi ? 'गलत / अस्पष्ट फोटो (Invalid Photo)' : 'Invalid or Unclear Photo')
                  : result.status === 'detected_pest'
                  ? (hi ? `संभावित कीट: ${result.pest?.name_hi || result.predicted_pest_key} (${result.confidence_pct}%)` : `Possible Pest: ${result.pest?.name_en || result.predicted_pest_key} (${result.confidence_pct}%)`)
                  : result.status === 'detected_damage'
                  ? (hi ? `संभावित कीट नुकसान: ${result.pest?.name_hi} (${result.confidence_pct}%)` : `Possible Pest Damage: ${result.pest?.name_en} (${result.confidence_pct}%)`)
                  : result.status === 'low_confidence'
                  ? (hi ? `कम विश्वास (${result.confidence_pct}%) — साफ फोटो लें` : `Low Confidence (${result.confidence_pct}%) — Retake Closer Photo`)
                  : (hi ? 'समर्पित मल्टी-पेस्ट मॉडल अभी प्रतीक्षित है' : 'Dedicated Multi-Pest Model Pending')}
              </strong>
              <p style={{ margin: '6px 0 0', fontSize: '0.9rem' }}>{result.notes}</p>
            </div>
          </div>
          {result.top_predictions?.length > 1 && (
            <div style={{ marginTop: 12, fontSize: '0.86rem', color: 'var(--color-text-muted)' }}>
              <strong>{hi ? 'अन्य संभावित कीट:' : 'Top Candidates:'}</strong>{' '}
              {result.top_predictions.map((c) => `${c.pest_key} (${c.confidence_pct}%)`).join(' • ')}
            </div>
          )}
          {result.pest?.prevention?.length > 0 && (
            <div style={{ marginTop: 12 }}>
              <strong style={{ color: 'var(--color-primary)' }}>{hi ? 'बचाव के उपाय (IPM):' : 'Prevention (IPM):'}</strong>
              <ul style={{ margin: '6px 0 0', paddingLeft: 18, fontSize: '0.9rem' }}>
                {result.pest.prevention.map((tip, i) => <li key={i}>{tip}</li>)}
              </ul>
            </div>
          )}
        </div>
      )}

      {history.length > 0 && (
        <div className="card">
          <h2 style={{ margin: '0 0 12px', fontSize: '1.08rem', color: 'var(--color-primary)' }}>
            {hi ? 'हाल की कीट जांच (History)' : 'Recent Pest Scan History'}
          </h2>
          <div style={{ display: 'grid', gap: 10 }}>
            {history.slice(0, 8).map((h) => (
              <div key={h.id} style={{ display: 'flex', gap: 12, alignItems: 'center', border: '1px solid var(--color-border)', borderRadius: 12, padding: 10 }}>
                <img src={resolveMediaUrl(h.image_url)} alt="Pest scan" style={{ width: 52, height: 52, objectFit: 'cover', borderRadius: 8, flexShrink: 0 }} />
                <div style={{ minWidth: 0, flex: 1 }}>
                  <div style={{ fontWeight: 700, fontSize: '0.9rem', color: 'var(--color-primary)' }}>
                    {h.predicted_pest_key || h.status} {h.confidence_pct > 0 ? `(${h.confidence_pct}%)` : ''}
                  </div>
                  <div style={{ fontSize: '0.78rem', color: 'var(--color-text-muted)' }}>
                    {h.model_version_tag} • {String(h.created_at || '').slice(0, 16).replace('T', ' ')}
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
