import { useEffect, useState } from 'react';
import { IndianRupee, MapPin, PlusCircle, Tractor, Trash2 } from 'lucide-react';
import { api } from '../services/api';
import { useLanguage } from '../context/LanguageContext';

export default function FarmsPage() {
  const { language } = useLanguage();
  const hi = language !== 'en';
  const [farms, setFarms] = useState([]);
  const [showAdd, setShowAdd] = useState(false);
  const [form, setForm] = useState({ name: '', location: '', total_area_acres: '', soil_type: 'Loamy' });
  const [fieldDraft, setFieldDraft] = useState({});
  const [expDraft, setExpDraft] = useState({});
  const [error, setError] = useState('');

  const load = () => api.listFarms().then((r) => setFarms(r.farms || [])).catch((e) => setError(e.message));
  useEffect(() => {
    load();
  }, []);

  const handleCreateFarm = async (e) => {
    e.preventDefault();
    await api.createFarm({
      name: form.name,
      location: form.location || null,
      total_area_acres: form.total_area_acres ? Number(form.total_area_acres) : null,
      soil_type: form.soil_type,
    });
    setForm({ name: '', location: '', total_area_acres: '', soil_type: 'Loamy' });
    setShowAdd(false);
    load();
  };

  const handleAddField = async (farmId) => {
    const fd = fieldDraft[farmId];
    if (!fd?.name) return;
    await api.addFarmField(farmId, {
      name: fd.name,
      current_crop: fd.current_crop || null,
      growing_stage: fd.growing_stage || 'vegetative',
      area_acres: fd.area_acres ? Number(fd.area_acres) : null,
    });
    setFieldDraft((p) => ({ ...p, [farmId]: {} }));
    load();
  };

  const handleAddExpense = async (farmId) => {
    const ex = expDraft[farmId];
    if (!ex?.amount_inr) return;
    await api.addFarmExpense(farmId, {
      category: ex.category || 'seed',
      amount_inr: Number(ex.amount_inr),
      description: ex.description || null,
    });
    setExpDraft((p) => ({ ...p, [farmId]: {} }));
    load();
  };

  return (
    <div className="container section">
      <div style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'space-between', alignItems: 'center', gap: 12, marginBottom: 22 }}>
        <div>
          <span className="section-eyebrow"><Tractor size={14} /> Farm Management</span>
          <h1 className="section-title" style={{ textAlign: 'left', margin: 0 }}>
            {hi ? 'मेरे खेत और खर्च प्रबंधन' : 'Multi-Farm & Expense Management'}
          </h1>
          <p className="section-subtitle" style={{ textAlign: 'left' }}>
            {hi ? 'एक ही खाते में कई खेत, प्लॉट, फसल अवस्था और खेती खर्च सुरक्षित रखें।' : 'Manage multiple farms, fields, crop stages, and farming expenses under one private account.'}
          </p>
        </div>
        <button type="button" className="btn btn-primary" onClick={() => setShowAdd((v) => !v)}>
          <PlusCircle size={18} /> <span>{hi ? 'नया खेत जोड़ें' : 'Add Farm'}</span>
        </button>
      </div>

      {error && <div className="alert alert-danger" style={{ marginBottom: 14 }}>{error}</div>}

      {showAdd && (
        <form onSubmit={handleCreateFarm} className="card" style={{ marginBottom: 20 }}>
          <div className="grid-4">
            <div className="field"><label>{hi ? 'खेत का नाम *' : 'Farm Name *'}</label><input className="input" required value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} /></div>
            <div className="field"><label>{hi ? 'स्थान' : 'Location'}</label><input className="input" value={form.location} onChange={(e) => setForm({ ...form, location: e.target.value })} /></div>
            <div className="field"><label>{hi ? 'क्षेत्रफल (एकड़)' : 'Area (Acres)'}</label><input className="input" type="number" step="0.1" min="0" value={form.total_area_acres} onChange={(e) => setForm({ ...form, total_area_acres: e.target.value })} /></div>
            <div className="field"><label>{hi ? 'मिट्टी' : 'Soil'}</label>
              <select className="select" value={form.soil_type} onChange={(e) => setForm({ ...form, soil_type: e.target.value })}>
                <option value="Loamy">Loamy</option><option value="Clay">Clay</option><option value="Sandy">Sandy</option><option value="Alluvial">Alluvial</option>
              </select>
            </div>
          </div>
          <button type="submit" className="btn btn-primary">{hi ? 'खेत सहेजें' : 'Save Farm'}</button>
        </form>
      )}

      {farms.length === 0 ? (
        <div className="card" style={{ textAlign: 'center', padding: 36 }}>
          <p style={{ color: 'var(--color-text-secondary)' }}>{hi ? 'अभी कोई खेत नहीं जोड़ा गया है।' : 'No farms added yet.'}</p>
        </div>
      ) : (
        <div style={{ display: 'grid', gap: 18 }}>
          {farms.map((f) => (
            <div key={f.id} className="card">
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', gap: 10, marginBottom: 14, flexWrap: 'wrap' }}>
                <div>
                  <h2 style={{ margin: 0, color: 'var(--color-primary)' }}>{f.name}</h2>
                  <div style={{ fontSize: '0.86rem', color: 'var(--color-text-muted)', display: 'flex', gap: 12, flexWrap: 'wrap' }}>
                    {f.location && <span><MapPin size={13} /> {f.location}</span>}
                    {f.total_area_acres && <span>{f.total_area_acres} acres</span>}
                    {f.soil_type && <span>{f.soil_type}</span>}
                  </div>
                </div>
                <div style={{ display: 'flex', gap: 8, alignItems: 'center' }}>
                  <span className="badge badge-warning"><IndianRupee size={13} /> {f.total_expenses_inr.toLocaleString('en-IN')}</span>
                  <button type="button" className="btn btn-danger btn-sm" onClick={() => api.deleteFarm(f.id).then(load)}><Trash2 size={14} /></button>
                </div>
              </div>

              <div className="grid-2">
                <div style={{ background: 'var(--color-bg)', padding: 12, borderRadius: 12 }}>
                  <strong style={{ color: 'var(--color-primary)', fontSize: '0.92rem' }}>{hi ? 'खेत के प्लॉट / फसलें' : 'Fields & Crops'}</strong>
                  <div style={{ display: 'grid', gap: 6, margin: '8px 0' }}>
                    {f.fields?.map((fl) => (
                      <div key={fl.id} style={{ background: '#fff', padding: 8, borderRadius: 8, fontSize: '0.85rem' }}>
                        <strong>{fl.name}</strong> — {fl.current_crop || '—'} ({fl.growing_stage || '—'})
                      </div>
                    ))}
                  </div>
                  <div style={{ display: 'flex', gap: 6, flexWrap: 'wrap' }}>
                    <input className="input" style={{ flex: '1 1 110px', padding: '7px 10px' }} placeholder="Field" value={fieldDraft[f.id]?.name || ''} onChange={(e) => setFieldDraft((p) => ({ ...p, [f.id]: { ...p[f.id], name: e.target.value } }))} />
                    <input className="input" style={{ flex: '1 1 110px', padding: '7px 10px' }} placeholder="Crop" value={fieldDraft[f.id]?.current_crop || ''} onChange={(e) => setFieldDraft((p) => ({ ...p, [f.id]: { ...p[f.id], current_crop: e.target.value } }))} />
                    <button type="button" className="btn btn-outline btn-sm" onClick={() => handleAddField(f.id)}>+ Add</button>
                  </div>
                </div>

                <div style={{ background: 'var(--color-bg)', padding: 12, borderRadius: 12 }}>
                  <strong style={{ color: 'var(--color-primary)', fontSize: '0.92rem' }}>{hi ? 'खेती खर्च (INR)' : 'Farming Expenses (INR)'}</strong>
                  <div style={{ display: 'grid', gap: 6, margin: '8px 0' }}>
                    {f.expenses?.slice(0, 5).map((ex) => (
                      <div key={ex.id} style={{ background: '#fff', padding: 8, borderRadius: 8, fontSize: '0.85rem', display: 'flex', justifyContent: 'space-between' }}>
                        <span>{ex.category}{ex.description ? ` — ${ex.description}` : ''}</span>
                        <strong>₹{ex.amount_inr}</strong>
                      </div>
                    ))}
                  </div>
                  <div style={{ display: 'flex', gap: 6, flexWrap: 'wrap' }}>
                    <select className="select" style={{ flex: '0 0 110px', padding: '7px 8px' }} value={expDraft[f.id]?.category || 'seed'} onChange={(e) => setExpDraft((p) => ({ ...p, [f.id]: { ...p[f.id], category: e.target.value } }))}>
                      <option value="seed">Seed</option><option value="fertilizer">Fertilizer</option><option value="irrigation">Irrigation</option><option value="labor">Labor</option><option value="equipment">Equipment</option><option value="other">Other</option>
                    </select>
                    <input className="input" style={{ flex: '1 1 90px', padding: '7px 10px' }} type="number" placeholder="₹ Amount" value={expDraft[f.id]?.amount_inr || ''} onChange={(e) => setExpDraft((p) => ({ ...p, [f.id]: { ...p[f.id], amount_inr: e.target.value } }))} />
                    <button type="button" className="btn btn-outline btn-sm" onClick={() => handleAddExpense(f.id)}>+ Add</button>
                  </div>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
