import { useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { Bookmark, BookmarkCheck, GraduationCap, MessageSquare, ShieldCheck } from 'lucide-react';
import { api, resolveMediaUrl } from '../services/api';
import { useAuth } from '../context/AuthContext';
import { useLanguage } from '../context/LanguageContext';

export default function LiveConsultPage() {
  const { user } = useAuth();
  const { language } = useLanguage();
  const hi = language !== 'en';
  const navigate = useNavigate();

  const [tab, setTab] = useState('experts');
  const [experts, setExperts] = useState([]);
  const [consults, setConsults] = useState([]);
  const [filterAvail, setFilterAvail] = useState('');
  const [selectedExpert, setSelectedExpert] = useState(null);
  const [cropName, setCropName] = useState('');
  const [question, setQuestion] = useState('');
  const [photo, setPhoto] = useState(null);
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);

  const loadExperts = () =>
    api.expertNetwork({ availability: filterAvail }).then((r) => setExperts(r.experts || [])).catch(() => {});

  const loadConsults = () => {
    if (!user) return;
    api.listLiveConsultations().then((r) => setConsults(r.consultations || [])).catch(() => {});
  };

  useEffect(() => {
    loadExperts();
    const timer = setInterval(loadExperts, 20000);
    return () => clearInterval(timer);
  }, [filterAvail]);

  useEffect(() => {
    loadConsults();
  }, [user]);

  const handleRequest = async (e) => {
    e.preventDefault();
    if (!user) {
      navigate('/auth');
      return;
    }
    setBusy(true);
    setError('');
    try {
      const fd = new FormData();
      fd.append('crop_name', cropName);
      fd.append('question', question);
      if (selectedExpert?.id) fd.append('expert_id', String(selectedExpert.id));
      if (photo) fd.append('file', photo);
      const created = await api.createLiveConsultation(fd);
      navigate(`/chat/${created.id}`);
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="container section">
      <div style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'space-between', alignItems: 'center', gap: 12, marginBottom: 22 }}>
        <div>
          <span className="section-eyebrow"><ShieldCheck size={14} /> Live Agricultural Expert Network</span>
          <h1 className="section-title" style={{ textAlign: 'left', margin: 0 }}>
            {hi ? 'लाइव कृषि विशेषज्ञ परामर्श' : 'Live Expert Consultation'}
          </h1>
        </div>
        <Link to="/expert/auth" className="btn btn-outline btn-sm">
          <GraduationCap size={16} />
          <span>{hi ? 'विशेषज्ञ लॉगिन / पंजीकरण' : 'Expert Login / Apply'}</span>
        </Link>
      </div>

      <div className="tabs" style={{ maxWidth: 440, marginBottom: 20 }}>
        <button type="button" className={`tab-btn${tab === 'experts' ? ' active' : ''}`} onClick={() => setTab('experts')}>
          {hi ? 'विशेषज्ञ खोजें' : 'Find Experts'} ({experts.length})
        </button>
        <button type="button" className={`tab-btn${tab === 'chats' ? ' active' : ''}`} onClick={() => setTab('chats')}>
          {hi ? 'मेरी बातचीत' : 'My Chats'} ({consults.length})
        </button>
      </div>

      {error && <div className="alert alert-danger" style={{ marginBottom: 14 }}>{error}</div>}

      {tab === 'experts' && (
        <div style={{ display: 'grid', gap: 20 }}>
          <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
            {['', 'online', 'busy', 'offline'].map((av) => (
              <button key={av || 'all'} type="button" className={`btn btn-sm ${filterAvail === av ? 'btn-primary' : 'btn-outline'}`} onClick={() => setFilterAvail(av)}>
                {av ? av.toUpperCase() : hi ? 'सभी' : 'All'}
              </button>
            ))}
          </div>

          {experts.length === 0 ? (
            <div className="card">
              <p style={{ margin: 0, color: 'var(--color-text-secondary)' }}>
                {hi
                  ? 'अभी कोई सत्यापित विशेषज्ञ ऑनलाइन नहीं है। हम नकली प्रोफाइल नहीं दिखाते — आप नीचे अपना प्रश्न छोड़ सकते हैं।'
                  : 'No verified experts are currently available for this filter. You can submit a question below for the next available verified expert.'}
              </p>
            </div>
          ) : (
            <div className="grid-3">
              {experts.map((ex) => (
                <div key={ex.id} className="card" style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
                      {ex.photo_url ? (
                        <img src={resolveMediaUrl(ex.photo_url)} alt={ex.name} style={{ width: 48, height: 48, borderRadius: 12, objectFit: 'cover' }} />
                      ) : (
                        <span className="icon-box icon-box-green" style={{ width: 44, height: 44, marginBottom: 0 }}>
                          <GraduationCap size={22} />
                        </span>
                      )}
                      <div>
                        <strong style={{ color: 'var(--color-primary)' }}>{ex.name}</strong>
                        <div style={{ fontSize: '0.78rem', display: 'flex', alignItems: 'center', gap: 5 }}>
                          <span style={{ width: 8, height: 8, borderRadius: 999, background: ex.availability_status === 'online' ? '#16a34a' : ex.availability_status === 'busy' ? '#eab308' : '#9ca3af' }} />
                          <span style={{ textTransform: 'capitalize' }}>{ex.availability_status}</span>
                        </div>
                      </div>
                    </div>
                    {user && (
                      <button type="button" className="btn btn-ghost btn-sm" style={{ padding: 4 }} onClick={() => api.toggleSaveExpert(ex.id).then(loadExperts)}>
                        {ex.is_saved ? <BookmarkCheck size={16} color="var(--color-primary)" /> : <Bookmark size={16} />}
                      </button>
                    )}
                  </div>
                  <span className="badge badge-healthy" style={{ alignSelf: 'flex-start' }}>✓ Verified</span>
                  <div style={{ fontSize: '0.86rem', fontWeight: 600 }}>{ex.qualification}</div>
                  <div style={{ fontSize: '0.84rem', color: 'var(--color-text-secondary)' }}>{ex.specialization} • {ex.experience_years} yrs</div>
                  <div style={{ fontSize: '0.78rem', color: 'var(--color-text-muted)' }}>Languages: {ex.languages}</div>
                  <button
                    type="button"
                    className="btn btn-primary btn-sm"
                    style={{ marginTop: 'auto' }}
                    onClick={() => {
                      setSelectedExpert(ex);
                      document.getElementById('consult-request-form')?.scrollIntoView({ behavior: 'smooth' });
                    }}
                  >
                    <MessageSquare size={15} />
                    <span>{ex.availability_status === 'online' ? (hi ? 'लाइव चैट शुरू करें' : 'Start Live Chat') : (hi ? 'सवाल भेजें' : 'Send Request')}</span>
                  </button>
                </div>
              ))}
            </div>
          )}

          <form id="consult-request-form" onSubmit={handleRequest} className="card">
            <h2 style={{ margin: '0 0 12px', color: 'var(--color-primary)' }}>
              {selectedExpert ? `Request Consultation with ${selectedExpert.name}` : (hi ? 'परामर्श अनुरोध भेजें' : 'Request Expert Consultation')}
            </h2>
            {selectedExpert && (
              <button type="button" className="btn btn-ghost btn-sm" style={{ marginBottom: 10 }} onClick={() => setSelectedExpert(null)}>
                Clear selected expert (route to any available expert)
              </button>
            )}
            <div className="grid-2">
              <div className="field"><label>Crop Name *</label><input className="input" required value={cropName} onChange={(e) => setCropName(e.target.value)} /></div>
              <div className="field"><label>Crop Photograph (optional)</label><input className="input" type="file" accept="image/jpeg,image/png,image/webp" onChange={(e) => setPhoto(e.target.files?.[0] || null)} /></div>
            </div>
            <div className="field"><label>Question *</label><textarea className="textarea" required value={question} onChange={(e) => setQuestion(e.target.value)} /></div>
            <button type="submit" className="btn btn-primary" disabled={busy}>
              {user ? (busy ? 'Sending...' : 'Initiate Consultation') : 'Sign In to Start Live Chat'}
            </button>
          </form>
        </div>
      )}

      {tab === 'chats' && (
        <div style={{ display: 'grid', gap: 12 }}>
          {!user ? (
            <div className="card" style={{ textAlign: 'center', padding: 36 }}>
              <Link to="/auth" className="btn btn-primary">Sign In to View Your Consultations</Link>
            </div>
          ) : consults.length === 0 ? (
            <div className="card" style={{ textAlign: 'center', padding: 36, color: 'var(--color-text-muted)' }}>
              No consultations yet.
            </div>
          ) : (
            consults.map((c) => (
              <Link key={c.id} to={`/chat/${c.id}`} className="card card-hover" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 12, flexWrap: 'wrap' }}>
                <div>
                  <strong style={{ color: 'var(--color-primary)' }}>{c.crop_name}</strong>
                  <div style={{ fontSize: '0.86rem', color: 'var(--color-text-secondary)' }}>
                    {c.expert_name ? `Expert: ${c.expert_name}` : 'Waiting for available expert'} • {c.last_message}
                  </div>
                </div>
                <div style={{ display: 'flex', gap: 8, alignItems: 'center' }}>
                  <span className="badge badge-info">{c.status}</span>
                  {c.unread_count > 0 && <span className="badge badge-diseased">{c.unread_count}</span>}
                </div>
              </Link>
            ))
          )}
        </div>
      )}
    </div>
  );
}
