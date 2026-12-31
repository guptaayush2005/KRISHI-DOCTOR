import { useState } from 'react';
import { Link } from 'react-router-dom';
import { Bug, Camera, CheckCircle2, FlaskConical, Leaf, ScanLine, ShieldAlert, Sparkles } from 'lucide-react';
import { api } from '../services/api';
import { useLanguage } from '../context/LanguageContext';

export default function UnifiedScannerPage() {
  const { language } = useLanguage();
  const hi = language !== 'en';
  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState('');
  const [cropHint, setCropHint] = useState('');
  const [res, setRes] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleFile = (f) => {
    setError('');
    setRes(null);
    if (!f) return;
    if (preview) URL.revokeObjectURL(preview);
    setFile(f);
    setPreview(URL.createObjectURL(f));
  };

  const runUnified = async () => {
    if (!file) return;
    setLoading(true);
    setError('');
    try {
      const fd = new FormData();
      fd.append('file', file);
      fd.append('language', language);
      if (cropHint) {
        fd.append('crop_hint', cropHint);
        const w6aKeys = ['wheat', 'sugarcane', 'cotton', 'groundnut'];
        const w6cKeys = ['jute', 'sunflower', 'black_gram', 'tea', 'coconut'];
        const w6dKeys = ['turmeric', 'pineapple', 'onion', 'watermelon'];
        const w6eKeys = ['spinach', 'mustard', 'coffee'];
        const w6fKeys = ['sesame', 'sorghum'];
        const w6gKeys = ['pigeon_pea', 'green_gram', 'broccoli', 'aloe_vera'];
        const w6hKeys = ['peas', 'litchi'];
        const w6iKeys = ['rubber'];
        const w6jKeys = ['garlic', 'tulsi', 'barley'];
        const w6kKeys = ['pearl_millet', 'black_pepper', 'pear'];
        const w6lKeys = ['lentil', 'lettuce', 'pomegranate'];
        if (w6aKeys.includes(cropHint)) {
          const w6a = await api.wave6aScan(fd);
          setRes({ ...w6a, _mode: 'wave6' });
        } else if (w6cKeys.includes(cropHint)) {
          const w6c = await api.wave6cScan(fd);
          setRes({ ...w6c, _mode: 'wave6' });
        } else if (w6dKeys.includes(cropHint)) {
          const w6d = await api.wave6dScan(fd);
          setRes({ ...w6d, _mode: 'wave6' });
        } else if (w6eKeys.includes(cropHint)) {
          const w6e = await api.wave6eScan(fd);
          setRes({ ...w6e, _mode: 'wave6' });
        } else if (w6fKeys.includes(cropHint)) {
          const w6f = await api.wave6fScan(fd);
          setRes({ ...w6f, _mode: 'wave6' });
        } else if (w6gKeys.includes(cropHint)) {
          const w6g = await api.wave6gScan(fd);
          setRes({ ...w6g, _mode: 'wave6' });
        } else if (w6hKeys.includes(cropHint)) {
          const w6h = await api.wave6hScan(fd);
          setRes({ ...w6h, _mode: 'wave6' });
        } else if (w6iKeys.includes(cropHint)) {
          const w6i = await api.wave6iScan(fd);
          setRes({ ...w6i, _mode: 'wave6' });
        } else if (w6jKeys.includes(cropHint)) {
          const w6j = await api.wave6jScan(fd);
          setRes({ ...w6j, _mode: 'wave6' });
        } else if (w6kKeys.includes(cropHint)) {
          const w6k = await api.wave6kScan(fd);
          setRes({ ...w6k, _mode: 'wave6' });
        } else if (w6lKeys.includes(cropHint)) {
          const w6l = await api.wave6lScan(fd);
          setRes({ ...w6l, _mode: 'wave6' });
        } else {
          const w6b = await api.wave6bScan(fd);
          setRes({ ...w6b, _mode: 'wave6' });
        }
      } else {
        setRes(await api.unifiedScan(fd));
      }
    } catch (e) {
      setError(e.message || 'Scan failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="container section" style={{ maxWidth: 960 }}>
      <div className="section-header" style={{ marginBottom: 20 }}>
        <span className="section-eyebrow">
          <Sparkles size={14} /> {hi ? 'एकीकृत AI फसल स्कैनर' : 'Unified Global AI Scanner'}
        </span>
        <h1 className="section-title">
          {hi ? 'एक फोटो से संपूर्ण जांच' : 'Crop • Disease • Pest • Nutrient Check'}
        </h1>
        <p className="section-subtitle">
          {hi
            ? 'एक ही फोटो पर क्वालिटी चेक, फसल पहचान, रोग जांच, कीट स्थिति और पोषक तत्व मॉडल स्टेटस एक साथ देखें।'
            : 'Single photo check across image quality, crop ID, disease screening, pest status, and nutrient model availability.'}
        </p>
      </div>

      <div className="card" style={{ marginBottom: 20 }}>
        <div style={{ marginBottom: 12 }}>
          <label htmlFor="unified-crop-hint" style={{ display: 'block', fontSize: '0.85rem', fontWeight: 600, marginBottom: 6 }}>
            {hi ? 'वैकल्पिक: फसल चुनें (Wave 6A–6L — 45 नई फसलें)' : 'Optional: Target Crop (Wave 6A–6L — 45 Crops)'}
          </label>
          <select id="unified-crop-hint" className="input" value={cropHint} onChange={(e) => { setCropHint(e.target.value); setRes(null); }}>
            <option value="">{hi ? 'ऑटो (सभी लाइव AI मॉडल एक साथ)' : 'Auto (All Live AI Models)'}</option>
            <optgroup label={hi ? 'Wave 6A — मुख्य खेत फसलें' : 'Wave 6A — Field Crops'}>
              <option value="wheat">{hi ? 'गेहूं (Wheat)' : 'Wheat'}</option>
              <option value="sugarcane">{hi ? 'गन्ना (Sugarcane)' : 'Sugarcane'}</option>
              <option value="cotton">{hi ? 'कपास (Cotton)' : 'Cotton'}</option>
              <option value="groundnut">{hi ? 'मूंगफली (Groundnut)' : 'Groundnut (Peanut)'}</option>
            </optgroup>
            <optgroup label={hi ? 'Wave 6B — 11 प्रमुख सब्ज़ियाँ' : 'Wave 6B — 11 Vegetables'}>
              <option value="brinjal">{hi ? 'बैंगन (Brinjal / Eggplant)' : 'Brinjal / Eggplant'}</option>
              <option value="okra">{hi ? 'भिंडी (Okra)' : 'Okra (Bhindi)'}</option>
              <option value="green_chilli">{hi ? 'हरी मिर्च (Green Chilli)' : 'Green Chilli'}</option>
              <option value="cabbage">{hi ? 'पत्तागोभी (Cabbage)' : 'Cabbage'}</option>
              <option value="cauliflower">{hi ? 'फूलगोभी (Cauliflower)' : 'Cauliflower'}</option>
              <option value="cucumber">{hi ? 'खीरा (Cucumber)' : 'Cucumber'}</option>
              <option value="bottle_gourd">{hi ? 'लौकी (Bottle Gourd)' : 'Bottle Gourd (Lauki)'}</option>
              <option value="bitter_gourd">{hi ? 'करेला (Bitter Gourd)' : 'Bitter Gourd (Karela)'}</option>
              <option value="ridge_gourd">{hi ? 'तोरई (Ridge Gourd)' : 'Ridge Gourd (Turai)'}</option>
              <option value="radish">{hi ? 'मूली (Radish)' : 'Radish'}</option>
              <option value="beans">{hi ? 'सेम / बीन्स (Beans)' : 'Common Beans'}</option>
            </optgroup>
            <optgroup label={hi ? 'Wave 6C — दलहन, तिलहन, चाय, नारियल, जूट' : 'Wave 6C — Pulses, Oilseeds & Plantation'}>
              <option value="black_gram">{hi ? 'उड़द (Black Gram)' : 'Black Gram (Urad)'}</option>
              <option value="sunflower">{hi ? 'सूरजमुखी (Sunflower)' : 'Sunflower'}</option>
              <option value="jute">{hi ? 'जूट / पटसन (Jute)' : 'Jute'}</option>
              <option value="tea">{hi ? 'चाय (Tea)' : 'Tea'}</option>
              <option value="coconut">{hi ? 'नारियल (Coconut)' : 'Coconut'}</option>
            </optgroup>
            <optgroup label={hi ? 'Wave 6D — हल्दी, प्याज़, तरबूज, अनानास' : 'Wave 6D — Turmeric, Onion, Watermelon & Pineapple'}>
              <option value="onion">{hi ? 'प्याज़ (Onion)' : 'Onion'}</option>
              <option value="turmeric">{hi ? 'हल्दी (Turmeric)' : 'Turmeric (Haldi)'}</option>
              <option value="watermelon">{hi ? 'तरबूज (Watermelon)' : 'Watermelon'}</option>
              <option value="pineapple">{hi ? 'अनानास (Pineapple)' : 'Pineapple'}</option>
            </optgroup>
            <optgroup label={hi ? 'Wave 6E — सरसों, पालक, कॉफ़ी' : 'Wave 6E — Mustard, Spinach & Coffee'}>
              <option value="mustard">{hi ? 'सरसों (Mustard / Sarson)' : 'Mustard (Sarson)'}</option>
              <option value="spinach">{hi ? 'पालक (Spinach / Palak)' : 'Spinach (Palak)'}</option>
              <option value="coffee">{hi ? 'कॉफ़ी (Coffee)' : 'Coffee'}</option>
            </optgroup>
            <optgroup label={hi ? 'Wave 6F — तिल, ज्वार' : 'Wave 6F — Sesame & Sorghum'}>
              <option value="sesame">{hi ? 'तिल (Sesame / Til)' : 'Sesame (Til)'}</option>
              <option value="sorghum">{hi ? 'ज्वार (Sorghum / Jowar)' : 'Sorghum (Jowar)'}</option>
            </optgroup>
            <optgroup label={hi ? 'Wave 6G — अरहर, मूंग, ब्रोकली, एलोवेरा' : 'Wave 6G — Pigeon Pea, Green Gram, Broccoli & Aloe Vera'}>
              <option value="pigeon_pea">{hi ? 'अरहर / तुअर (Pigeon Pea)' : 'Pigeon Pea (Arhar / Tur)'}</option>
              <option value="green_gram">{hi ? 'मूंग (Green Gram / Moong)' : 'Green Gram (Moong)'}</option>
              <option value="broccoli">{hi ? 'ब्रोकली (Broccoli)' : 'Broccoli'}</option>
              <option value="aloe_vera">{hi ? 'एलोवेरा (Aloe Vera)' : 'Aloe Vera'}</option>
            </optgroup>
            <optgroup label={hi ? 'Wave 6H — मटर, लीची' : 'Wave 6H — Peas & Litchi'}>
              <option value="peas">{hi ? 'मटर (Peas / Matar)' : 'Peas (Matar)'}</option>
              <option value="litchi">{hi ? 'लीची (Litchi / Lychee)' : 'Litchi (Lychee)'}</option>
            </optgroup>
            <optgroup label={hi ? 'Wave 6I — रबर' : 'Wave 6I — Rubber'}>
              <option value="rubber">{hi ? 'रबर (Rubber)' : 'Rubber'}</option>
            </optgroup>
            <optgroup label={hi ? 'Wave 6J — लहसुन, तुलसी, जौ' : 'Wave 6J — Garlic, Tulsi & Barley'}>
              <option value="garlic">{hi ? 'लहसुन (Garlic / Lahsun)' : 'Garlic (Lahsun)'}</option>
              <option value="tulsi">{hi ? 'तुलसी (Holy Basil / Tulsi)' : 'Holy Basil (Tulsi)'}</option>
              <option value="barley">{hi ? 'जौ (Barley / Jau)' : 'Barley (Jau)'}</option>
            </optgroup>
            <optgroup label={hi ? 'Wave 6K — बाजरा, काली मिर्च, नाशपाती' : 'Wave 6K — Pearl Millet, Black Pepper & Pear'}>
              <option value="pearl_millet">{hi ? 'बाजरा (Pearl Millet / Bajra)' : 'Pearl Millet (Bajra)'}</option>
              <option value="black_pepper">{hi ? 'काली मिर्च (Black Pepper)' : 'Black Pepper (Kali Mirch)'}</option>
              <option value="pear">{hi ? 'नाशपाती (Pear / Nashpati)' : 'Pear (Nashpati)'}</option>
            </optgroup>
            <optgroup label={hi ? 'Wave 6L — मसूर, लेट्यूस, अनार' : 'Wave 6L — Lentil, Lettuce & Pomegranate'}>
              <option value="lentil">{hi ? 'मसूर (Lentil / Masoor)' : 'Lentil (Masoor)'}</option>
              <option value="lettuce">{hi ? 'लेट्यूस (Lettuce)' : 'Lettuce (Salad Patta)'}</option>
              <option value="pomegranate">{hi ? 'अनार (Pomegranate / Anar)' : 'Pomegranate (Anar)'}</option>
            </optgroup>
          </select>
        </div>
        <input type="file" accept="image/jpeg,image/png,image/webp" className="input" style={{ marginBottom: 12 }} onChange={(e) => handleFile(e.target.files?.[0])} />
        {preview && (
          <div className="preview-wrap" style={{ marginBottom: 14 }}>
            <img src={preview} alt="Unified scan preview" />
          </div>
        )}
        {error && <div className="alert alert-danger" style={{ marginBottom: 12 }}>{error}</div>}
        <button type="button" className="btn btn-primary btn-lg btn-block" disabled={!file || loading} onClick={runUnified}>
          <ScanLine size={18} />
          <span>{loading ? (hi ? 'जांच हो रही है...' : 'Analyzing...') : (hi ? 'संपूर्ण AI जांच शुरू करें' : 'Run Unified AI Analysis')}</span>
        </button>
      </div>

      {res && (
        <div style={{ display: 'grid', gap: 14 }}>
          {res.status === 'not_plant' ? (
            <div className="alert alert-danger">
              <ShieldAlert size={22} style={{ flexShrink: 0 }} />
              <div>
                <strong>{hi ? 'गलत फोटो (Wrong Photo)' : 'Wrong Photo — Not a Crop Leaf'}</strong>
                <p style={{ margin: '4px 0 0' }}>
                  {hi ? 'कृपया केवल फसल या पत्ती की साफ़ फोटो अपलोड करें।' : 'Please upload a clear close-up photo of a crop leaf.'}
                </p>
              </div>
            </div>
          ) : res._mode === 'wave6' ? (
            <div className="card">
              <h2 style={{ margin: '0 0 8px', fontSize: '1.05rem', color: 'var(--color-primary)', display: 'flex', alignItems: 'center', gap: 6 }}>
                <Leaf size={18} /> {res.crop_name} — {res.disease_name || res.status}
              </h2>
              <div style={{ fontSize: '0.92rem', marginBottom: 8 }}>
                <strong>{hi ? 'भरोसा (Confidence):' : 'Confidence:'}</strong> {res.confidence_pct || 0}%{' '}
                {res.model_version && <span className="badge badge-success" style={{ marginLeft: 6 }}>{res.model_version}</span>}
              </div>
              {res.report?.summary && <p style={{ margin: '0 0 8px', fontSize: '0.9rem' }}>{res.report.summary}</p>}
              {Array.isArray(res.report?.prevention) && res.report.prevention.length > 0 && (
                <ul style={{ margin: '0 0 10px', paddingLeft: 18, fontSize: '0.88rem' }}>
                  {res.report.prevention.slice(0, 4).map((p, i) => <li key={i}>{p}</li>)}
                </ul>
              )}
              <p style={{ margin: 0, fontSize: '0.8rem', color: 'var(--color-text-muted)' }}>{res.disclaimer}</p>
            </div>
          ) : (
            <div className="grid-2">
              <div className="card">
                <h2 style={{ margin: '0 0 8px', fontSize: '1.02rem', color: 'var(--color-primary)', display: 'flex', alignItems: 'center', gap: 6 }}>
                  <Leaf size={17} /> {hi ? 'फसल व रोग (v3.0 • 50 classes)' : 'Crop & Disease (v3.0 • 50 classes)'}
                </h2>
                <div style={{ fontSize: '0.92rem' }}>
                  <div><strong>{hi ? 'फसल:' : 'Crop:'}</strong> {res.crop?.crop_name || '—'} ({res.crop?.confidence_pct || 0}%)</div>
                  <div><strong>{hi ? 'रोग:' : 'Disease:'}</strong> {res.disease?.disease_name || res.status} ({res.disease?.confidence_pct || 0}%)</div>
                  <div style={{ marginTop: 6 }}><span className="badge badge-success">{res.model_version}</span></div>
                </div>
              </div>

              {res.field_crops && (
                <div className="card">
                  <h2 style={{ margin: '0 0 8px', fontSize: '1.02rem', color: 'var(--color-primary)', display: 'flex', alignItems: 'center', gap: 6 }}>
                    <Leaf size={17} /> {hi ? 'मुख्य खेत फसलें (Wave 6A)' : 'Field Crops (Wave 6A)'}
                  </h2>
                  <div style={{ fontSize: '0.9rem' }}>
                    <div><strong>{hi ? 'फसल:' : 'Crop:'}</strong> {res.field_crops.crop_name || '—'}</div>
                    <div><strong>{hi ? 'स्थिति:' : 'Result:'}</strong> {res.field_crops.disease_name || res.field_crops.status} ({res.field_crops.confidence_pct || 0}%)</div>
                    {res.field_crops.model_version && <div style={{ marginTop: 6 }}><span className="badge badge-success">{res.field_crops.model_version}</span></div>}
                  </div>
                </div>
              )}

              {res.vegetables && (
                <div className="card">
                  <h2 style={{ margin: '0 0 8px', fontSize: '1.02rem', color: 'var(--color-primary)', display: 'flex', alignItems: 'center', gap: 6 }}>
                    <Leaf size={17} /> {hi ? 'सब्ज़ियाँ (Wave 6B • 11 फसलें)' : 'Vegetables (Wave 6B • 11 crops)'}
                  </h2>
                  <div style={{ fontSize: '0.9rem' }}>
                    <div><strong>{hi ? 'फसल:' : 'Crop:'}</strong> {res.vegetables.crop_name || '—'}</div>
                    <div><strong>{hi ? 'स्थिति:' : 'Result:'}</strong> {res.vegetables.disease_name || res.vegetables.status} ({res.vegetables.confidence_pct || 0}%)</div>
                    {res.vegetables.model_version && <div style={{ marginTop: 6 }}><span className="badge badge-success">{res.vegetables.model_version}</span></div>}
                  </div>
                </div>
              )}

              <div className="card">
                <h2 style={{ margin: '0 0 8px', fontSize: '1.02rem', color: 'var(--color-primary)', display: 'flex', alignItems: 'center', gap: 6 }}>
                  <Bug size={17} /> {hi ? 'कीट जांच (Wave 3 • 7 pests)' : 'Pest Screening (Wave 3 • 7 pests)'}
                </h2>
                <p style={{ margin: 0, fontSize: '0.88rem', color: 'var(--color-text-secondary)' }}>
                  <strong>{res.pest?.detected || res.pest?.status}:</strong> {res.pest?.note}
                </p>
                {res.pest?.model_version && <div style={{ marginTop: 6 }}><span className="badge badge-neutral">{res.pest.model_version}</span></div>}
              </div>

              <div className="card">
                <h2 style={{ margin: '0 0 8px', fontSize: '1.02rem', color: 'var(--color-primary)', display: 'flex', alignItems: 'center', gap: 6 }}>
                  <FlaskConical size={17} /> {hi ? 'पोषक तत्व (Wave 4 • 8 nutrients)' : 'Nutrient Screening (Wave 4 • 8 nutrients)'}
                </h2>
                <p style={{ margin: 0, fontSize: '0.88rem', color: 'var(--color-text-secondary)' }}>
                  <strong>{res.nutrient?.detected || res.nutrient?.status}:</strong> {res.nutrient?.note}
                </p>
                {res.nutrient?.model_version && <div style={{ marginTop: 6 }}><span className="badge badge-neutral">{res.nutrient.model_version}</span></div>}
              </div>

              <div className="card">
                <h2 style={{ margin: '0 0 8px', fontSize: '1.02rem', color: 'var(--color-primary)', display: 'flex', alignItems: 'center', gap: 6 }}>
                  <CheckCircle2 size={17} /> {hi ? 'अस्वीकरण व अगला कदम' : 'Next Steps'}
                </h2>
                <p style={{ margin: '0 0 10px', fontSize: '0.82rem', color: 'var(--color-text-muted)' }}>{res.disclaimer}</p>
                <Link to="/assistant" className="btn btn-outline btn-sm">
                  <Camera size={14} /> <span>{hi ? 'AI सहायक से पूछें' : 'Ask RAG AI Assistant'}</span>
                </Link>
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
