import { useEffect, useRef, useState } from 'react';
import { Link, Navigate, useNavigate } from 'react-router-dom';
import { AlertTriangle, Check, MessageSquare, ShieldCheck, X } from 'lucide-react';
import { api, resolveMediaUrl } from '../services/api';
import { useAuth } from '../context/AuthContext';

export default function ExpertDashboardPage() {
  const { user, loading: authLoading } = useAuth();
  const navigate = useNavigate();
  const wsRef = useRef(null);

  const [profile, setProfile] = useState(null);
  const [consults, setConsults] = useState([]);
  const [tab, setTab] = useState('incoming');
  const [notice, setNotice] = useState('');
  const [error, setError] = useState('');

  const loadAll = async () => {
    try {
      const [me, list] = await Promise.all([api.expertMe(), api.listLiveConsultations()]);
      setProfile(me);
      setConsults(list.consultations || []);
    } catch (err) {
      setError(err.message);
    }
  };

  useEffect(() => {
    if (!user || (user.role !== 'expert' && user.role !== 'admin')) return;
    loadAll();

    // Heartbeat every 30s keeps online status alive & prevents stale presence
    const hb = setInterval(() => {
      api.expertHeartbeat().catch(() => {});
    }, 30000);

    // Live WebSocket notification listener for instant incoming requests
    let alive = true;
    const connectWs = () => {
      if (!alive) return;
      const ws = new WebSocket(api.wsUrl('/ws/notifications'));
      wsRef.current = ws;
      ws.onmessage = (ev) => {
        try {
          const data = JSON.parse(ev.data);
          if (data.event === 'incoming_consultation') {
            setNotice(`New consultation request: ${data.consultation?.crop_name}`);
            loadAll();
          } else if (data.event === 'new_message' || data.event === 'verification_update') {
            loadAll();
          }
        } catch {
          // ignore
        }
      };
      ws.onclose = () => {
        if (alive) setTimeout(connectWs, 4000);
      };
    };
    connectWs();

    return () => {
      alive = false;
      clearInterval(hb);
      wsRef.current?.close();
    };
  }, [user]);

  if (authLoading) return <div className="container section"><div className="skeleton" style={{ height: 220 }} /></div>;
  if (!user) return <Navigate to="/expert/auth" replace />;
  if (user.role !== 'expert' && user.role !== 'admin') return <Navigate to="/live-experts" replace />;

  const handleAvailability = async (status) => {
    setError('');
    try {
      const updated = await api.expertSetAvailability(status);
      setProfile(updated);
    } catch (err) {
      setError(err.message);
    }
  };

  const handleAccept = async (id) => {
    setError('');
    try {
      await api.acceptConsultation(id);
      navigate(`/chat/${id}`);
    } catch (err) {
      setError(err.message);
      loadAll();
    }
  };

  const handleReject = async (id) => {
    await api.rejectConsultation(id).catch((e) => setError(e.message));
    loadAll();
  };

  const incoming = consults.filter((c) => ['requested', 'waiting'].includes(c.status));
  const active = consults.filter((c) => ['accepted', 'active'].includes(c.status));
  const completed = consults.filter((c) => ['completed', 'rejected', 'cancelled'].includes(c.status));
  const visibleList = tab === 'incoming' ? incoming : tab === 'active' ? active : completed;

  return (
    <div className="container section">
      <div style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'space-between', alignItems: 'center', gap: 14, marginBottom: 20 }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 14 }}>
          {profile?.photo_url ? (
            <img src={resolveMediaUrl(profile.photo_url)} alt={profile.name} style={{ width: 58, height: 58, borderRadius: 16, objectFit: 'cover' }} />
          ) : (
            <div className="icon-box icon-box-green" style={{ width: 58, height: 58, marginBottom: 0 }}>
              <ShieldCheck size={28} />
            </div>
          )}
          <div>
            <h1 style={{ margin: 0, fontSize: '1.5rem', color: 'var(--color-primary)' }}>
              {profile?.name || user.name}
            </h1>
            <div style={{ fontSize: '0.86rem', color: 'var(--color-text-secondary)' }}>
              {profile?.qualification} • {profile?.specialization}
            </div>
          </div>
        </div>

        {/* Real-time Availability Controls */}
        <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
          {['online', 'busy', 'offline'].map((st) => (
            <button
              key={st}
              type="button"
              className={`btn btn-sm ${profile?.raw_availability === st ? (st === 'online' ? 'btn-secondary' : st === 'busy' ? 'btn-outline' : 'btn-danger') : 'btn-outline'}`}
              onClick={() => handleAvailability(st)}
              disabled={st !== 'offline' && !profile?.is_verified}
            >
              <span style={{ width: 9, height: 9, borderRadius: 999, background: st === 'online' ? '#16a34a' : st === 'busy' ? '#eab308' : '#9ca3af' }} />
              <span style={{ textTransform: 'capitalize' }}>{st}</span>
            </button>
          ))}
        </div>
      </div>

      {profile && !profile.is_verified && (
        <div className="alert alert-warning" style={{ marginBottom: 18 }}>
          <AlertTriangle size={20} style={{ flexShrink: 0 }} />
          <span>
            Verification Status: <strong>{profile.verification_status}</strong>. An administrator must approve your credentials before you can go Online or accept live consultations.
            {profile.admin_notes ? ` Note: ${profile.admin_notes}` : ''}
          </span>
        </div>
      )}

      {notice && <div className="alert alert-success" style={{ marginBottom: 14 }}>{notice}</div>}
      {error && <div className="alert alert-danger" style={{ marginBottom: 14 }}>{error}</div>}

      <div className="grid-4" style={{ marginBottom: 20 }}>
        <div className="card"><small>Incoming Requests</small><div style={{ fontSize: '1.8rem', fontWeight: 800, color: 'var(--color-primary)' }}>{incoming.length}</div></div>
        <div className="card"><small>Active Chats</small><div style={{ fontSize: '1.8rem', fontWeight: 800, color: 'var(--color-secondary-dark)' }}>{active.length}</div></div>
        <div className="card"><small>Completed / Closed</small><div style={{ fontSize: '1.8rem', fontWeight: 800 }}>{completed.length}</div></div>
        <div className="card"><small>Live Status</small><div style={{ fontSize: '1.3rem', fontWeight: 800, textTransform: 'capitalize', color: profile?.availability_status === 'online' ? 'var(--color-secondary-dark)' : 'var(--color-text-muted)' }}>{profile?.availability_status || 'offline'}</div></div>
      </div>

      <div className="tabs" style={{ maxWidth: 460 }}>
        <button type="button" className={`tab-btn${tab === 'incoming' ? ' active' : ''}`} onClick={() => setTab('incoming')}>Incoming ({incoming.length})</button>
        <button type="button" className={`tab-btn${tab === 'active' ? ' active' : ''}`} onClick={() => setTab('active')}>Active ({active.length})</button>
        <button type="button" className={`tab-btn${tab === 'completed' ? ' active' : ''}`} onClick={() => setTab('completed')}>Completed ({completed.length})</button>
      </div>

      <div style={{ display: 'grid', gap: 14 }}>
        {visibleList.length === 0 ? (
          <div className="card" style={{ textAlign: 'center', padding: 36, color: 'var(--color-text-muted)' }}>
            No consultations in this queue yet.
          </div>
        ) : (
          visibleList.map((c) => (
            <div key={c.id} className="card" style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'space-between', alignItems: 'center', gap: 14 }}>
              <div style={{ flex: '1 1 280px' }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 4 }}>
                  <strong style={{ color: 'var(--color-primary)', fontSize: '1.05rem' }}>{c.crop_name}</strong>
                  <span className="badge badge-neutral">{c.status}</span>
                  {c.unread_count > 0 && <span className="badge badge-diseased">{c.unread_count} unread</span>}
                </div>
                <div style={{ fontSize: '0.86rem', color: 'var(--color-text-secondary)' }}>
                  Farmer: <strong>{c.farmer_name}</strong> — {c.last_message}
                </div>
              </div>
              <div style={{ display: 'flex', gap: 8 }}>
                {['requested', 'waiting'].includes(c.status) ? (
                  <>
                    <button type="button" className="btn btn-secondary btn-sm" onClick={() => handleAccept(c.id)}>
                      <Check size={15} /> Accept
                    </button>
                    <button type="button" className="btn btn-danger btn-sm" onClick={() => handleReject(c.id)}>
                      <X size={15} /> Reject
                    </button>
                  </>
                ) : (
                  <Link to={`/chat/${c.id}`} className="btn btn-primary btn-sm">
                    <MessageSquare size={15} /> Open Chat
                  </Link>
                )}
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  );
}
