import { useEffect, useState } from 'react';
import { Calendar, Camera, MapPin, PlusCircle, Sprout, Trash2 } from 'lucide-react';
import { api, resolveMediaUrl } from '../services/api';
import { useLanguage } from '../context/LanguageContext';

export default function MonitoringPage() {
  const { language } = useLanguage();
  const hi = language !== 'en';

  const [crops, setCrops] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showAdd, setShowAdd] = useState(false);
  const [form, setForm] = useState({ crop_name: '', variety: '', sowing_date: '', field_location: '', area_acres: '', notes: '' });
  const [activeLogCropId, setActiveLogCropId] = useState(null);
  const [logStage, setLogStage] = useState('vegetative');
  const [logNotes, setLogNotes] = useState('');
  const [logFile, setLogFile] = useState(null);
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);

  const load = async () => {
    setLoading(true);
    try {
      const res = await api.listCrops();
      setCrops(res.crops || []);
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []);

  const handleCreate = async (e) => {
    e.preventDefault();
    setBusy(true);
    setError('');
    try {
      await api.createCrop({
        crop_name: form.crop_name,
        crop_key: form.crop_name.toLowerCase().includes('tomato') || form.crop_name.includes('टमाटर')
          ? 'tomato'
          : form.crop_name.toLowerCase().includes('potato') || form.crop_name.includes('आलू')
          ? 'potato'
          : form.crop_name.toLowerCase().includes('pepper') || form.crop_name.includes('मिर्च')
          ? 'bell_pepper'
          : null,
        variety: form.variety || null,
        sowing_date: form.sowing_date || null,
        field_location: form.field_location || null,
        area_acres: form.area_acres ? Number(form.area_acres) : null,
        notes: form.notes || null,
      });
      setForm({ crop_name: '', variety: '', sowing_date: '', field_location: '', area_acres: '', notes: '' });
      setShowAdd(false);
      load();
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  };

  const handleAddLog = async (e, cropId) => {
    e.preventDefault();
    setBusy(true);
    setError('');
    try {
      const fd = new FormData();
      fd.append('growth_stage', logStage);
      if (logNotes.trim()) fd.append('notes', logNotes.trim());
      if (logFile) fd.append('file', logFile);
      await api.addCropLog(cropId, fd);
      setActiveLogCropId(null);
      setLogNotes('');
      setLogFile(null);
      load();
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  };

  const handleDelete = async (id) => {
    try {
      await api.deleteCrop(id);
      load();
    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <div className="container section">
      <div style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'space-between', alignItems: 'center', gap: 12, marginBottom: 22 }}>
        <div>
          <span className="section-eyebrow"><Sprout size={14} /> Crop Health Monitoring</span>
          <h1 className="section-title" style={{ textAlign: 'left', margin: 0 }}>
            {hi ? 'फसल स्वास्थ्य निगरानी' : 'AI Crop Health Monitoring'}
          </h1>
          <p className="section-subtitle" style={{ textAlign: 'left' }}>
            {hi ? 'अपनी फसलें जोड़ें, समय-समय पर फोटो अपलोड करें और पहले व आज की स्थिति की तुलना करें।' : 'Add your crops, upload periodic photos, and compare previous vs. current crop conditions.'}
          </p>
        </div>
        <button type="button" className="btn btn-primary" onClick={() => setShowAdd((v) => !v)}>
          <PlusCircle size={18} />
          <span>{hi ? 'नई फसल जोड़ें' : 'Add Crop'}</span>
        </button>
      </div>

      {error && <div className="alert alert-danger" style={{ marginBottom: 16 }}>{error}</div>}

      {showAdd && (
        <form onSubmit={handleCreate} className="card" style={{ marginBottom: 22 }}>
          <h2 style={{ margin: '0 0 14px', fontSize: '1.1rem', color: 'var(--color-primary)' }}>
            {hi ? 'नई फसल का विवरण' : 'New Crop Details'}
          </h2>
          <div className="grid-3">
            <div className="field">
              <label>{hi ? 'फसल का नाम *' : 'Crop Name *'}</label>
              <input className="input" required placeholder={hi ? 'जैसे: टमाटर' : 'e.g., Tomato'} value={form.crop_name} onChange={(e) => setForm({ ...form, crop_name: e.target.value })} />
            </div>
            <div className="field">
              <label>{hi ? 'किस्म (Variety)' : 'Variety'}</label>
              <input className="input" placeholder={hi ? 'जैसे: Pusa Ruby' : 'e.g., Pusa Ruby'} value={form.variety} onChange={(e) => setForm({ ...form, variety: e.target.value })} />
            </div>
            <div className="field">
              <label>{hi ? 'बुवाई की तारीख' : 'Sowing Date'}</label>
              <input className="input" type="date" value={form.sowing_date} onChange={(e) => setForm({ ...form, sowing_date: e.target.value })} />
            </div>
            <div className="field">
              <label>{hi ? 'खेत का स्थान' : 'Field Location'}</label>
              <input className="input" placeholder={hi ? 'गाँव / जिला' : 'Village / District'} value={form.field_location} onChange={(e) => setForm({ ...form, field_location: e.target.value })} />
            </div>
            <div className="field">
              <label>{hi ? 'क्षेत्रफल (एकड़)' : 'Area (Acres)'}</label>
              <input className="input" type="number" step="0.1" min="0" value={form.area_acres} onChange={(e) => setForm({ ...form, area_acres: e.target.value })} />
            </div>
            <div className="field">
              <label>{hi ? 'नोट्स' : 'Notes'}</label>
              <input className="input" value={form.notes} onChange={(e) => setForm({ ...form, notes: e.target.value })} />
            </div>
          </div>
          <button type="submit" className="btn btn-primary" disabled={busy}>
            {hi ? 'फसल सुरक्षित करें' : 'Save Crop'}
          </button>
        </form>
      )}

      {loading ? (
        <div className="skeleton" style={{ height: 180 }} />
      ) : crops.length === 0 ? (
        <div className="card" style={{ textAlign: 'center', padding: 40 }}>
          <Sprout size={36} color="var(--color-primary)" style={{ margin: '0 auto 10px' }} />
          <p style={{ color: 'var(--color-text-secondary)' }}>
            {hi ? 'अभी कोई फसल ट्रैक नहीं हो रही है। "नई फसल जोड़ें" पर क्लिक करें।' : 'No crops added yet. Click "Add Crop" to start periodic tracking.'}
          </p>
        </div>
      ) : (
        <div style={{ display: 'grid', gap: 18 }}>
          {crops.map((crop) => (
            <div key={crop.id} className="card">
              <div style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'space-between', alignItems: 'flex-start', gap: 10, marginBottom: 14 }}>
                <div>
                  <h2 style={{ margin: '0 0 4px', color: 'var(--color-primary)' }}>
                    {crop.crop_name} {crop.variety ? `• ${crop.variety}` : ''}
                  </h2>
                  <div style={{ display: 'flex', flexWrap: 'wrap', gap: 14, fontSize: '0.86rem', color: 'var(--color-text-muted)' }}>
                    {crop.sowing_date && <span style={{ display: 'inline-flex', alignItems: 'center', gap: 4 }}><Calendar size={14} /> {crop.sowing_date}</span>}
                    {crop.field_location && <span style={{ display: 'inline-flex', alignItems: 'center', gap: 4 }}><MapPin size={14} /> {crop.field_location}</span>}
                    <span>{crop.log_count} {hi ? 'निगरानी प्रविष्टियाँ' : 'progress entries'}</span>
                  </div>
                </div>
                <div style={{ display: 'flex', gap: 8 }}>
                  <button type="button" className="btn btn-outline btn-sm" onClick={() => setActiveLogCropId(activeLogCropId === crop.id ? null : crop.id)}>
                    <Camera size={15} />
                    <span>{hi ? 'फोटो / अपडेट जोड़ें' : 'Add Photo / Log'}</span>
                  </button>
                  <button type="button" className="btn btn-danger btn-sm" onClick={() => handleDelete(crop.id)} aria-label="Delete crop">
                    <Trash2 size={15} />
                  </button>
                </div>
              </div>

              {activeLogCropId === crop.id && (
                <form onSubmit={(e) => handleAddLog(e, crop.id)} style={{ background: 'var(--color-surface-alt)', padding: 14, borderRadius: 12, marginBottom: 14 }}>
                  <div className="grid-3">
                    <div className="field">
                      <label>{hi ? 'वृद्धि अवस्था' : 'Growth Stage'}</label>
                      <select className="select" value={logStage} onChange={(e) => setLogStage(e.target.value)}>
                        <option value="seedling">{hi ? 'अंकुरण / नर्सरी' : 'Seedling'}</option>
                        <option value="vegetative">{hi ? 'बढ़वार अवस्था' : 'Vegetative'}</option>
                        <option value="flowering">{hi ? 'फूल अवस्था' : 'Flowering'}</option>
                        <option value="fruiting">{hi ? 'फल अवस्था' : 'Fruiting'}</option>
                        <option value="harvest">{hi ? 'तुड़ाई / कटाई' : 'Harvest'}</option>
                      </select>
                    </div>
                    <div className="field">
                      <label>{hi ? 'फसल फोटो (AI जाँच होगी)' : 'Crop Photo (AI analyzed)'}</label>
                      <input type="file" accept="image/jpeg,image/png,image/webp" className="input" onChange={(e) => setLogFile(e.target.files?.[0] || null)} />
                    </div>
                    <div className="field">
                      <label>{hi ? 'नोट्स' : 'Notes'}</label>
                      <input className="input" value={logNotes} onChange={(e) => setLogNotes(e.target.value)} />
                    </div>
                  </div>
                  <button type="submit" className="btn btn-primary btn-sm" disabled={busy}>
                    {hi ? 'प्रगति सहेजें' : 'Save Progress'}
                  </button>
                </form>
              )}

              {crop.comparison && (
                <div style={{ marginBottom: 14, padding: 14, borderRadius: 12, background: 'var(--color-primary-soft)' }}>
                  <strong style={{ fontSize: '0.9rem', color: 'var(--color-primary)', display: 'block', marginBottom: 10 }}>
                    {hi ? 'प्रगति तुलना: पहली बनाम नवीनतम स्थिति' : 'Progress Comparison: First vs. Latest'}
                  </strong>
                  <div className="grid-2">
                    {[
                      { label: hi ? 'पहली प्रविष्टि' : 'First Entry', item: crop.comparison.first },
                      { label: hi ? 'नवीनतम प्रविष्टि' : 'Latest Entry', item: crop.comparison.latest },
                    ].map(({ label, item }) => (
                      <div key={item.id} style={{ background: '#fff', padding: 10, borderRadius: 10, display: 'flex', gap: 10, alignItems: 'center' }}>
                        {item.image_url && (
                          <img src={resolveMediaUrl(item.image_url)} alt={label} style={{ width: 64, height: 64, objectFit: 'cover', borderRadius: 8 }} />
                        )}
                        <div style={{ fontSize: '0.84rem' }}>
                          <strong>{label}</strong>
                          <div>{item.growth_stage} • <span className={`badge ${item.health_status === 'healthy' ? 'badge-healthy' : item.health_status === 'diseased' ? 'badge-diseased' : 'badge-neutral'}`}>{item.health_status}</span></div>
                          <small style={{ color: 'var(--color-text-muted)' }}>{String(item.recorded_at || '').slice(0, 10)}</small>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {crop.logs?.length > 0 && (
                <div style={{ display: 'flex', gap: 10, overflowX: 'auto', paddingBottom: 6 }}>
                  {crop.logs.map((lg) => (
                    <div key={lg.id} style={{ minWidth: 160, background: 'var(--color-bg)', border: '1px solid var(--color-border)', borderRadius: 12, padding: 10 }}>
                      {lg.image_url && <img src={resolveMediaUrl(lg.image_url)} alt={lg.growth_stage} style={{ width: '100%', height: 96, objectFit: 'cover', borderRadius: 8, marginBottom: 6 }} />}
                      <div style={{ fontSize: '0.82rem', fontWeight: 700 }}>{lg.growth_stage}</div>
                      <span className={`badge ${lg.health_status === 'healthy' ? 'badge-healthy' : lg.health_status === 'diseased' ? 'badge-diseased' : 'badge-neutral'}`} style={{ marginTop: 4 }}>
                        {lg.health_status}{lg.confidence_pct != null ? ` ${lg.confidence_pct}%` : ''}
                      </span>
                      <div style={{ fontSize: '0.75rem', color: 'var(--color-text-muted)', marginTop: 4 }}>{String(lg.recorded_at || '').slice(0, 10)}</div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
