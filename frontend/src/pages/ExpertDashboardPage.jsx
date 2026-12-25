import { useEffect, useRef, useState } from 'react';
import { Link, Navigate, useNavigate } from 'react-router-dom';
import { AlertTriangle, Check, IndianRupee, MessageSquare, ShieldCheck, X } from 'lucide-react';
import { api, resolveMediaUrl } from '../services/api';
import { useAuth } from '../context/AuthContext';

const STATUS_LABELS = {
  pending_payment: 'Pending Payment',
  payment_successful: 'Payment Successful',
  requested: 'Waiting for Expert',
  waiting: 'Waiting for Expert',
  accepted: 'Accepted',
  rejected: 'Rejected',
  active: 'Active',
  completed: 'Completed',
  cancelled: 'Cancelled',
  refund_pending: 'Refund Pending',
  refunded: 'Refunded',
};

export default function ExpertDashboardPage() {
  const { user, loading: authLoading } = useAuth();
  const navigate = useNavigate();
  const wsRef = useRef(null);

  const [profile, setProfile] = useState(null);
  const [consults, setConsults] = useState([]);
  const [earnings, setEarnings] = useState(null);
  const [tab, setTab] = useState('incoming');
  const [profForm, setProfForm] = useState({
    consultation_fee_inr: '0',
    state: '',
    district: '',
    specialization: '',
    experience_years: '0',
    bio: '',
  });
  const [notice, setNotice] = useState('');
  const [error, setError] = useState('');
  const [saving, setSaving] = useState(false);

  const loadAll = async () => {
    try {
      const [me, list, earn] = await Promise.all([
        api.expertMe(),
        api.listLiveConsultations(),
        api.expertEarnings().catch(() => null),
      ]);
      setProfile(me);
      setConsults(list.consultations || []);
      if (earn) setEarnings(earn);
      setProfForm({
        consultation_fee_inr: String(me.consultation_fee_inr ?? 0),
        state: me.state || '',
        district: me.district || '',
        specialization: me.specialization || '',
        experience_years: String(me.experience_years ?? 0),
        bio: me.bio || '',
      });
    } catch (err) {
      setError(err.message);
    }
  };

  useEffect(() => {
    if (!user || (user.role !== 'expert' && user.role !== 'admin')) return;
    loadAll();

    const hb = setInterval(() => {
      api.expertHeartbeat().catch(() => {});
    }, 30000);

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

  const handleSaveProfile = async (e) => {
    e.preventDefault();
    setSaving(true);
    setError('');
    setNotice('');
    try {
      await api.expertUpdateProfile({
        consultation_fee_inr: Number(profForm.consultation_fee_inr || 0),
        state: profForm.state,
        district: profForm.district,
        specialization: profForm.specialization,
        experience_years: Number(profForm.experience_years || 0),
        bio: profForm.bio,
      });
      setNotice('Profile & consultation fee updated.');
      await loadAll();
    } catch (err) {
      setError(err.message);
    } finally {
      setSaving(false);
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

  const incoming = consults.filter((c) => ['requested', 'waiting', 'payment_successful'].includes(c.status));
  const active = consults.filter((c) => ['accepted', 'active'].includes(c.status));
  const completed = consults.filter((c) => ['completed', 'rejected', 'cancelled', 'refund_pending', 'refunded'].includes(c.status));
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
              {profile?.qualification} • {profile?.specialization} • Fee: <strong>{profile?.consultation_fee_inr > 0 ? `₹${profile.consultation_fee_inr}` : 'Free'}</strong>
            </div>
          </div>
        </div>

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
        <div className="card"><small>Net Earnings (Paid)</small><div style={{ fontSize: '1.8rem', fontWeight: 800, color: 'var(--color-primary)' }}>₹{earnings?.gross_earned_inr ?? 0}</div></div>
        <div className="card"><small>Consultation Fee</small><div style={{ fontSize: '1.6rem', fontWeight: 800 }}>{profile?.consultation_fee_inr > 0 ? `₹${profile.consultation_fee_inr}` : 'Free'}</div></div>
      </div>

      <div className="tabs" style={{ flexWrap: 'wrap', marginBottom: 18 }}>
        <button type="button" className={`tab-btn${tab === 'incoming' ? ' active' : ''}`} onClick={() => setTab('incoming')}>Incoming ({incoming.length})</button>
        <button type="button" className={`tab-btn${tab === 'active' ? ' active' : ''}`} onClick={() => setTab('active')}>Active ({active.length})</button>
        <button type="button" className={`tab-btn${tab === 'completed' ? ' active' : ''}`} onClick={() => setTab('completed')}>History ({completed.length})</button>
        <button type="button" className={`tab-btn${tab === 'earnings' ? ' active' : ''}`} onClick={() => setTab('earnings')}>Earnings</button>
        <button type="button" className={`tab-btn${tab === 'profile' ? ' active' : ''}`} onClick={() => setTab('profile')}>Profile &amp; Fee</button>
      </div>

      {['incoming', 'active', 'completed'].includes(tab) && (
        <div style={{ display: 'grid', gap: 14 }}>
          {visibleList.length === 0 ? (
            <div className="card" style={{ textAlign: 'center', padding: 36, color: 'var(--color-text-muted)' }}>
              No consultations in this queue yet.
            </div>
          ) : (
            visibleList.map((c) => (
              <div key={c.id} className="card" style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'space-between', alignItems: 'center', gap: 14 }}>
                <div style={{ flex: '1 1 280px' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: 8, flexWrap: 'wrap', marginBottom: 4 }}>
                    <strong style={{ color: 'var(--color-primary)', fontSize: '1.05rem' }}>{c.crop_name}</strong>
                    <span className="badge badge-neutral">{STATUS_LABELS[c.status] || c.status}</span>
                    {c.total_payable_inr > 0 && (
                      <span className={`badge ${c.payment_status === 'paid' ? 'badge-healthy' : 'badge-warning'}`}>
                        ₹{c.consultation_fee_inr} • {c.payment_status}
                      </span>
                    )}
                    {c.unread_count > 0 && <span className="badge badge-diseased">{c.unread_count} unread</span>}
                  </div>
                  <div style={{ fontSize: '0.86rem', color: 'var(--color-text-secondary)' }}>
                    Farmer: <strong>{c.farmer_name}</strong> — {c.last_message}
                  </div>
                </div>
                <div style={{ display: 'flex', gap: 8 }}>
                  {['requested', 'waiting', 'payment_successful'].includes(c.status) ? (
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
      )}

      {tab === 'earnings' && (
        <div className="card">
          <h2 style={{ margin: '0 0 12px', color: 'var(--color-primary)', fontSize: '1.1rem', display: 'flex', alignItems: 'center', gap: 8 }}>
            <IndianRupee size={18} /> Consultation Earnings &amp; Payment Status
          </h2>
          <div style={{ display: 'flex', gap: 10, flexWrap: 'wrap', marginBottom: 14 }}>
            <span className="badge badge-healthy">Paid Bookings: {earnings?.total_paid_bookings ?? 0}</span>
            <span className="badge badge-info">Completed: {earnings?.completed_consultations ?? 0}</span>
            <span className="badge badge-neutral">Platform Charges: ₹{earnings?.platform_charges_inr ?? 0}</span>
            <span className="badge badge-warning">Avg Rating: {earnings?.average_rating ?? 'No reviews yet'}</span>
          </div>
          <div className="table-scroll">
            <table className="data-table">
              <thead><tr><th>ID</th><th>Consult</th><th>Provider</th><th>Expert Payout</th><th>Platform Fee</th><th>Status</th><th>Txn ID</th></tr></thead>
              <tbody>
                {(earnings?.payments || []).map((p) => (
                  <tr key={p.id}>
                    <td>#{p.id}</td>
                    <td>#{p.consultation_id}</td>
                    <td>{p.provider}</td>
                    <td><strong>₹{p.expert_payout_inr}</strong></td>
                    <td>₹{p.platform_fee_inr}</td>
                    <td><span className={`badge ${p.status === 'paid' ? 'badge-healthy' : p.status === 'failed' ? 'badge-diseased' : 'badge-warning'}`}>{p.status}</span></td>
                    <td style={{ fontSize: '0.78rem' }}>{p.payment_id || p.order_id}</td>
                  </tr>
                ))}
                {!earnings?.payments?.length && (
                  <tr><td colSpan={7} style={{ color: 'var(--color-text-muted)' }}>No paid consultation transactions yet.</td></tr>
                )}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {tab === 'profile' && (
        <form onSubmit={handleSaveProfile} className="card" style={{ maxWidth: 680 }}>
          <h2 style={{ margin: '0 0 14px', color: 'var(--color-primary)', fontSize: '1.1rem' }}>Update Profile &amp; Consultation Fee</h2>
          <div className="grid-2">
            <div className="field">
              <label>Consultation Fee (₹, 0 = Free)</label>
              <input className="input" type="number" min="0" max="50000" value={profForm.consultation_fee_inr} onChange={(e) => setProfForm({ ...profForm, consultation_fee_inr: e.target.value })} />
            </div>
            <div className="field">
              <label>Experience (Years)</label>
              <input className="input" type="number" min="0" max="70" value={profForm.experience_years} onChange={(e) => setProfForm({ ...profForm, experience_years: e.target.value })} />
            </div>
            <div className="field">
              <label>State</label>
              <input className="input" value={profForm.state} onChange={(e) => setProfForm({ ...profForm, state: e.target.value })} />
            </div>
            <div className="field">
              <label>District</label>
              <input className="input" value={profForm.district} onChange={(e) => setProfForm({ ...profForm, district: e.target.value })} />
            </div>
          </div>
          <div className="field">
            <label>Specialization</label>
            <input className="input" value={profForm.specialization} onChange={(e) => setProfForm({ ...profForm, specialization: e.target.value })} />
          </div>
          <div className="field">
            <label>Short Introduction</label>
            <textarea className="textarea" value={profForm.bio} onChange={(e) => setProfForm({ ...profForm, bio: e.target.value })} />
          </div>
          <button type="submit" className="btn btn-primary" disabled={saving}>
            {saving ? 'Saving...' : 'Save Profile & Fee'}
          </button>
        </form>
      )}
    </div>
  );
}
