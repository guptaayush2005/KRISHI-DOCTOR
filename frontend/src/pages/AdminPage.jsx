import { useEffect, useState } from 'react';
import { Navigate, Link } from 'react-router-dom';
import {
  Activity,
  AlertTriangle,
  Cpu,
  Database,
  Eye,
  Globe2,
  Shield,
  Trash2,
  UserCheck,
  Users,
  UserX,
} from 'lucide-react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { api, resolveMediaUrl } from '../services/api';
import { useAuth } from '../context/AuthContext';
import { useLanguage } from '../context/LanguageContext';

export default function AdminPage() {
  const { user, loading: authLoading } = useAuth();
  const { language, t } = useLanguage();

  const [tab, setTab] = useState('overview');
  const [overview, setOverview] = useState(null);
  const [analytics, setAnalytics] = useState(null);
  const [startDate, setStartDate] = useState('');
  const [endDate, setEndDate] = useState('');
  const [users, setUsers] = useState([]);
  const [scans, setScans] = useState([]);
  const [experts, setExperts] = useState([]);
  const [rtStatus, setRtStatus] = useState(null);
  const [chatReports, setChatReports] = useState([]);
  const [commForm, setCommForm] = useState({ commission_percent: '10', fixed_fee_inr: '0' });
  const [commNotice, setCommNotice] = useState('');
  const [payData, setPayData] = useState({ count: 0, total_paid_gross_inr: 0, total_platform_earnings_inr: 0, payments: [] });
  const [bcForm, setBcForm] = useState({ notif_type: 'announcement', title: '', message: '' });
  const [bcNotice, setBcNotice] = useState('');
  const [expForm, setExpForm] = useState({ name: '', qualification: '', specialization: '', district: '' });
  const [userSearch, setUserSearch] = useState('');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const loadAll = async () => {
    setLoading(true);
    setError('');
    try {
      const [ov, an, us, sc, ex, rt, cr, cm, pd] = await Promise.all([
        api.adminOverview(language),
        api.adminAnalytics({ startDate, endDate, lang: language }),
        api.adminUsers(userSearch.trim()),
        api.adminScans({ lang: language }),
        api.adminExpertApplications().catch(() => ({ experts: [] })),
        api.adminRealtimeStatus().catch(() => null),
        api.adminChatReports().catch(() => ({ reports: [] })),
        api.adminGetCommissions().catch(() => null),
        api.adminListPayments().catch(() => ({ count: 0, total_paid_gross_inr: 0, total_platform_earnings_inr: 0, payments: [] })),
      ]);
      setOverview(ov);
      setAnalytics(an);
      setUsers(us.users || []);
      setScans(sc.scans || []);
      setExperts(ex.experts || []);
      setRtStatus(rt);
      setChatReports(cr.reports || []);
      if (cm) setCommForm({ commission_percent: String(cm.commission_percent ?? 10), fixed_fee_inr: String(cm.fixed_fee_inr ?? 0) });
      if (pd) setPayData(pd);
    } catch (err) {
      setError(err.message || 'Admin access denied or unavailable.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (user && user.role === 'admin') {
      loadAll();
    }
  }, [user, language]);

  const handleSearchUsers = async (e) => {
    e.preventDefault();
    try {
      const us = await api.adminUsers(userSearch.trim());
      setUsers(us.users || []);
    } catch (err) {
      setError(err.message);
    }
  };

  const handleToggleUserStatus = async (target) => {
    setError('');
    try {
      await api.adminSetUserStatus(target.id, !target.is_active);
      loadAll();
    } catch (err) {
      setError(err.message);
    }
  };

  const handleDeleteScan = async (scanId) => {
    setError('');
    try {
      await api.adminDeleteScan(scanId);
      loadAll();
    } catch (err) {
      setError(err.message);
    }
  };

  if (authLoading) {
    return (
      <div className="container section">
        <div className="skeleton" style={{ height: 220 }} />
      </div>
    );
  }

  // Strict client-side guard (backend also strictly enforces require_admin -> 401/403)
  if (!user) return <Navigate to="/auth" replace />;
  if (user.role !== 'admin') return <Navigate to="/dashboard" replace />;

  const totals = overview?.totals || {};
  const health = overview?.system_health || {};
  const model = health.model || {};

  return (
    <div className="container section">
      <div style={{ marginBottom: 22 }}>
        <span className="section-eyebrow">
          <Shield size={14} /> RBAC Protected
        </span>
        <h1 style={{ margin: '0 0 4px', fontSize: 'clamp(1.5rem, 3vw, 2.1rem)', color: 'var(--color-primary)' }}>
          {t('adminTitle')}
        </h1>
        <p style={{ margin: 0, color: 'var(--color-text-secondary)' }}>{t('adminSubtitle')}</p>
      </div>

      {error && (
        <div className="alert alert-danger" style={{ marginBottom: 18 }}>
          <AlertTriangle size={18} />
          <span>{error}</span>
        </div>
      )}

      <div className="tabs" role="tablist" style={{ maxWidth: 820, marginBottom: 22 }}>
        {[
          { id: 'overview', label: t('adminTabOverview') },
          { id: 'analytics', label: 'Analytics & Logs' },
          { id: 'experts', label: 'Experts & Broadcast' },
          { id: 'moderation', label: 'Moderation' },
          { id: 'users', label: t('adminTabUsers') },
          { id: 'scans', label: t('adminTabScans') },
        ].map((tb) => (
          <button
            key={tb.id}
            type="button"
            role="tab"
            aria-selected={tab === tb.id}
            className={`tab-btn${tab === tb.id ? ' active' : ''}`}
            onClick={() => setTab(tb.id)}
          >
            {tb.label}
          </button>
        ))}
      </div>

      {tab === 'overview' && (
        <>
          <div className="grid-4" style={{ marginBottom: 22 }}>
            <div className="card">
              <div className="icon-box" style={{ width: 42, height: 42, marginBottom: 8 }}>
                <Users size={20} />
              </div>
              <div style={{ fontSize: '0.82rem', color: 'var(--color-text-muted)' }}>{t('adminUsers')}</div>
              <div style={{ fontSize: '1.85rem', fontWeight: 800, color: 'var(--color-primary)' }}>
                {loading && !overview ? '—' : totals.total_farmers ?? 0}
              </div>
              <small style={{ color: 'var(--color-text-muted)' }}>
                {t('adminActive')}: {totals.active_users ?? 0} • {t('adminSuspended')}: {totals.suspended_users ?? 0}
              </small>
            </div>

            <div className="card">
              <div className="icon-box icon-box-green" style={{ width: 42, height: 42, marginBottom: 8 }}>
                <Activity size={20} />
              </div>
              <div style={{ fontSize: '0.82rem', color: 'var(--color-text-muted)' }}>{t('adminScans')}</div>
              <div style={{ fontSize: '1.85rem', fontWeight: 800, color: 'var(--color-primary)' }}>
                {loading && !overview ? '—' : totals.total_scans ?? 0}
              </div>
              <small style={{ color: 'var(--color-text-muted)' }}>
                {t('filterHealthy')}: {totals.healthy_scans ?? 0} • {t('filterDiseased')}: {totals.diseased_scans ?? 0}
              </small>
            </div>

            <div className="card">
              <div className="icon-box icon-box-yellow" style={{ width: 42, height: 42, marginBottom: 8 }}>
                <Cpu size={20} />
              </div>
              <div style={{ fontSize: '0.82rem', color: 'var(--color-text-muted)' }}>AI Model</div>
              <div style={{ fontSize: '1.25rem', fontWeight: 800, color: model.loaded ? 'var(--color-secondary-dark)' : 'var(--color-danger)' }}>
                {model.loaded ? 'Loaded' : 'Offline'}
              </div>
              <small style={{ color: 'var(--color-text-muted)' }}>
                {model.num_classes || 0} classes • {model.model_size_mb || '?'} MB
              </small>
            </div>

            <div className="card">
              <div className="icon-box" style={{ width: 42, height: 42, marginBottom: 8 }}>
                <Database size={20} />
              </div>
              <div style={{ fontSize: '0.82rem', color: 'var(--color-text-muted)' }}>API & Database</div>
              <div style={{ fontSize: '1.25rem', fontWeight: 800, color: 'var(--color-secondary-dark)' }}>
                {health.api_status === 'online' ? 'Online' : '—'}
              </div>
              <small style={{ color: 'var(--color-text-muted)' }}>
                DB: {health.database || '—'} • Messages: {totals.contact_messages ?? 0}
              </small>
            </div>
          </div>

          <div className="grid-2" style={{ marginBottom: 22 }}>
            <div className="card">
              <h2 style={{ margin: '0 0 14px', fontSize: '1.05rem', color: 'var(--color-primary)' }}>
                {t('chartDiseases')}
              </h2>
              {overview?.disease_stats?.length > 0 ? (
                <div style={{ width: '100%', height: 260 }}>
                  <ResponsiveContainer>
                    <BarChart data={overview.disease_stats.slice(0, 7)} layout="vertical" margin={{ left: 10, right: 20 }}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#e2e8e0" />
                      <XAxis type="number" allowDecimals={false} />
                      <YAxis dataKey="name" type="category" width={120} tick={{ fontSize: 11 }} />
                      <Tooltip />
                      <Bar dataKey="count" fill="#14532D" radius={[0, 8, 8, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              ) : (
                <p style={{ color: 'var(--color-text-muted)' }}>No disease detections recorded yet.</p>
              )}
            </div>

            <div className="card">
              <h2 style={{ margin: '0 0 14px', fontSize: '1.05rem', color: 'var(--color-primary)', display: 'flex', alignItems: 'center', gap: 8 }}>
                <Globe2 size={18} />
                <span>{t('adminLangUsage')}</span>
              </h2>
              {overview?.language_stats?.length > 0 ? (
                <div style={{ width: '100%', height: 260 }}>
                  <ResponsiveContainer>
                    <BarChart data={overview.language_stats}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#e2e8e0" />
                      <XAxis dataKey="name" tick={{ fontSize: 11 }} />
                      <YAxis allowDecimals={false} />
                      <Tooltip />
                      <Legend />
                      <Bar dataKey="users" name="Users" fill="#22C55E" radius={[4, 4, 0, 0]} />
                      <Bar dataKey="scans" name="Scans" fill="#14532D" radius={[4, 4, 0, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              ) : (
                <p style={{ color: 'var(--color-text-muted)' }}>No language statistics yet.</p>
              )}
            </div>
          </div>

          <div className="card">
            <h2 style={{ margin: '0 0 12px', fontSize: '1.05rem', color: 'var(--color-primary)' }}>
              {t('adminSystemHealth')}
            </h2>
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: 10 }}>
              <span className="badge badge-healthy">API: {health.api_status || 'unknown'}</span>
              <span className="badge badge-info">Architecture: {model.architecture || '—'}</span>
              <span className="badge badge-neutral">Uptime: {health.uptime_seconds ?? 0}s</span>
              <span className={`badge ${health.google_signin_configured ? 'badge-healthy' : 'badge-warning'}`}>
                Google Sign-In: {health.google_signin_configured ? 'Configured' : 'Not set'}
              </span>
              <span className={`badge ${health.gemini_assistant_configured ? 'badge-healthy' : 'badge-warning'}`}>
                Gemini Assistant: {health.gemini_assistant_configured ? 'Live' : 'Built-in KB'}
              </span>
            </div>
          </div>
        </>
      )}

      {tab === 'analytics' && (
        <div style={{ display: 'grid', gap: 18 }}>
          <div className="card">
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: 10, alignItems: 'flex-end' }}>
              <div className="field" style={{ marginBottom: 0 }}>
                <label>Start Date</label>
                <input type="date" className="input" value={startDate} onChange={(e) => setStartDate(e.target.value)} />
              </div>
              <div className="field" style={{ marginBottom: 0 }}>
                <label>End Date</label>
                <input type="date" className="input" value={endDate} onChange={(e) => setEndDate(e.target.value)} />
              </div>
              <button type="button" className="btn btn-primary btn-sm" onClick={loadAll}>Apply Filter</button>
              <button type="button" className="btn btn-outline btn-sm" onClick={() => api.exportAdminCsv({ startDate, endDate }).catch((e) => setError(e.message))}>
                Export CSV Report
              </button>
            </div>
          </div>

          <div className="grid-4">
            <div className="card"><small>Daily Active Users (24h)</small><div style={{ fontSize: '1.7rem', fontWeight: 800, color: 'var(--color-primary)' }}>{analytics?.kpis?.daily_active_users ?? 0}</div></div>
            <div className="card"><small>Tracked Crops</small><div style={{ fontSize: '1.7rem', fontWeight: 800, color: 'var(--color-primary)' }}>{analytics?.kpis?.tracked_crops ?? 0}</div></div>
            <div className="card"><small>Soil Reports</small><div style={{ fontSize: '1.7rem', fontWeight: 800, color: 'var(--color-primary)' }}>{analytics?.kpis?.soil_reports ?? 0}</div></div>
            <div className="card"><small>System Errors</small><div style={{ fontSize: '1.7rem', fontWeight: 800, color: 'var(--color-danger)' }}>{analytics?.kpis?.system_errors ?? 0}</div></div>
          </div>

          <div className="card">
            <h2 style={{ margin: '0 0 12px', color: 'var(--color-primary)', fontSize: '1.05rem' }}>Most Frequently Analyzed Crops</h2>
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: 10 }}>
              {(analytics?.top_crops || []).map((c) => (
                <span key={c.key} className="badge badge-healthy" style={{ padding: '7px 14px' }}>{c.name}: {c.count}</span>
              ))}
              {(!analytics?.top_crops?.length) && <span style={{ color: 'var(--color-text-muted)' }}>No crop scans in selected range.</span>}
            </div>
          </div>

          <div className="card">
            <h2 style={{ margin: '0 0 12px', color: 'var(--color-primary)', fontSize: '1.05rem' }}>Recent System Logs</h2>
            <div className="table-scroll">
              <table className="data-table">
                <thead><tr><th>Level</th><th>Path</th><th>Message</th><th>Time</th></tr></thead>
                <tbody>
                  {(analytics?.system_logs || []).map((l) => (
                    <tr key={l.id}>
                      <td><span className="badge badge-diseased">{l.level}</span></td>
                      <td>{l.path}</td>
                      <td>{l.message}</td>
                      <td>{String(l.created_at || '').slice(0, 19)}</td>
                    </tr>
                  ))}
                  {(!analytics?.system_logs?.length) && (
                    <tr><td colSpan={4} style={{ color: 'var(--color-text-muted)' }}>No system errors recorded.</td></tr>
                  )}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}

      {tab === 'experts' && (
        <div style={{ display: 'grid', gap: 18 }}>
          <form
            className="card"
            onSubmit={async (e) => {
              e.preventDefault();
              await api.adminAddExpert(expForm);
              setExpForm({ name: '', qualification: '', specialization: '', district: '' });
              loadAll();
            }}
          >
            <h2 style={{ margin: '0 0 12px', color: 'var(--color-primary)', fontSize: '1.08rem' }}>Add Verified Agricultural Expert</h2>
            <div className="grid-4">
              <input className="input" required placeholder="Expert Name" value={expForm.name} onChange={(e) => setExpForm({ ...expForm, name: e.target.value })} />
              <input className="input" required placeholder="Qualification" value={expForm.qualification} onChange={(e) => setExpForm({ ...expForm, qualification: e.target.value })} />
              <input className="input" required placeholder="Specialization" value={expForm.specialization} onChange={(e) => setExpForm({ ...expForm, specialization: e.target.value })} />
              <input className="input" placeholder="District" value={expForm.district} onChange={(e) => setExpForm({ ...expForm, district: e.target.value })} />
            </div>
            <button type="submit" className="btn btn-primary btn-sm" style={{ marginTop: 12 }}>Add &amp; Verify Expert</button>

            {experts.length > 0 && (
              <div className="table-scroll" style={{ marginTop: 14 }}>
                <table className="data-table">
                  <thead><tr><th>Name</th><th>Qualification</th><th>Specialization</th><th>Fee</th><th>Status</th><th>Action</th></tr></thead>
                  <tbody>
                    {experts.map((ex) => (
                      <tr key={ex.id}>
                        <td><strong>{ex.name}</strong><div style={{ fontSize: '0.76rem', color: 'var(--color-text-muted)' }}>{[ex.district, ex.state].filter(Boolean).join(', ')}</div></td>
                        <td>{ex.qualification}</td>
                        <td>{ex.specialization}</td>
                        <td>{ex.consultation_fee_inr > 0 ? `₹${ex.consultation_fee_inr}` : 'Free'}</td>
                        <td><span className={`badge ${ex.verification_status === 'approved' ? 'badge-healthy' : ex.verification_status === 'rejected' || ex.verification_status === 'suspended' ? 'badge-diseased' : 'badge-warning'}`}>{ex.verification_status || (ex.is_verified ? 'approved' : 'pending')}</span></td>
                        <td>
                          <div style={{ display: 'flex', gap: 5, flexWrap: 'wrap' }}>
                            <button type="button" className="btn btn-secondary btn-sm" onClick={() => api.adminReviewExpert(ex.id, { action: 'approved' }).then(loadAll)}>Approve</button>
                            <button type="button" className="btn btn-outline btn-sm" onClick={() => api.adminReviewExpert(ex.id, { action: 'rejected' }).then(loadAll)}>Reject</button>
                            <button type="button" className="btn btn-danger btn-sm" onClick={() => api.adminReviewExpert(ex.id, { action: 'suspended' }).then(loadAll)}>Suspend</button>
                          </div>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </form>

          <form
            className="card"
            onSubmit={async (e) => {
              e.preventDefault();
              setCommNotice('');
              await api.adminUpdateCommissions({
                commission_percent: Number(commForm.commission_percent || 0),
                fixed_fee_inr: Number(commForm.fixed_fee_inr || 0),
              });
              setCommNotice('Platform commission updated.');
              loadAll();
            }}
          >
            <h2 style={{ margin: '0 0 12px', color: 'var(--color-primary)', fontSize: '1.08rem' }}>Platform Commission Settings</h2>
            {commNotice && <div className="alert alert-success" style={{ marginBottom: 12 }}>{commNotice}</div>}
            <div className="grid-3">
              <div className="field"><label>Commission (%)</label><input className="input" type="number" step="0.5" min="0" max="50" value={commForm.commission_percent} onChange={(e) => setCommForm({ ...commForm, commission_percent: e.target.value })} /></div>
              <div className="field"><label>Fixed Fee (₹)</label><input className="input" type="number" min="0" max="500" value={commForm.fixed_fee_inr} onChange={(e) => setCommForm({ ...commForm, fixed_fee_inr: e.target.value })} /></div>
              <div style={{ display: 'flex', alignItems: 'flex-end', paddingBottom: 14 }}>
                <button type="submit" className="btn btn-primary btn-sm">Save Commission</button>
              </div>
            </div>
          </form>

          <div className="card">
            <h2 style={{ margin: '0 0 12px', color: 'var(--color-primary)', fontSize: '1.08rem' }}>Paid Consultation Records</h2>
            <div style={{ display: 'flex', gap: 10, flexWrap: 'wrap', marginBottom: 12 }}>
              <span className="badge badge-info">Transactions: {payData.count}</span>
              <span className="badge badge-healthy">Total Paid Gross: ₹{payData.total_paid_gross_inr}</span>
              <span className="badge badge-warning">Platform Earnings: ₹{payData.total_platform_earnings_inr}</span>
            </div>
            <div className="table-scroll">
              <table className="data-table">
                <thead><tr><th>ID</th><th>Consult</th><th>Farmer</th><th>Expert</th><th>Total</th><th>Platform</th><th>Provider</th><th>Status</th><th>Action</th></tr></thead>
                <tbody>
                  {(payData.payments || []).map((p) => (
                    <tr key={p.id}>
                      <td>#{p.id}</td>
                      <td>#{p.consultation_id}</td>
                      <td>{p.farmer_name}</td>
                      <td>{p.expert_name || '-'}</td>
                      <td><strong>₹{p.amount_inr}</strong></td>
                      <td>₹{p.platform_fee_inr}</td>
                      <td>{p.provider}</td>
                      <td><span className={`badge ${p.status === 'paid' ? 'badge-healthy' : p.status === 'failed' ? 'badge-diseased' : 'badge-warning'}`}>{p.status}</span></td>
                      <td>
                        {p.status === 'paid' && (
                          <button type="button" className="btn btn-outline btn-sm" onClick={() => api.adminRefundConsultation(p.consultation_id, 'refund_pending').then(loadAll)}>Mark Refund Pending</button>
                        )}
                        {p.status === 'refund_pending' && (
                          <button type="button" className="btn btn-secondary btn-sm" onClick={() => api.adminRefundConsultation(p.consultation_id, 'refunded').then(loadAll)}>Mark Refunded</button>
                        )}
                      </td>
                    </tr>
                  ))}
                  {!payData.payments?.length && (
                    <tr><td colSpan={9} style={{ color: 'var(--color-text-muted)' }}>No payment records yet.</td></tr>
                  )}
                </tbody>
              </table>
            </div>
          </div>

          <form
            className="card"
            onSubmit={async (e) => {
              e.preventDefault();
              setBcNotice('');
              const res = await api.adminBroadcastNotif(bcForm);
              setBcNotice(`Broadcast sent to ${res.sent_to_users} active users.`);
              setBcForm({ notif_type: 'announcement', title: '', message: '' });
            }}
          >
            <h2 style={{ margin: '0 0 12px', color: 'var(--color-primary)', fontSize: '1.08rem' }}>Broadcast Notification</h2>
            {bcNotice && <div className="alert alert-success" style={{ marginBottom: 12 }}>{bcNotice}</div>}
            <div className="grid-3">
              <select className="select" value={bcForm.notif_type} onChange={(e) => setBcForm({ ...bcForm, notif_type: e.target.value })}>
                <option value="announcement">Announcement</option>
                <option value="weather">Weather Alert</option>
                <option value="disease">Disease Precaution</option>
                <option value="scheme">Scheme Update</option>
                <option value="season">Seasonal Reminder</option>
              </select>
              <input className="input" required placeholder="Title" value={bcForm.title} onChange={(e) => setBcForm({ ...bcForm, title: e.target.value })} />
              <input className="input" required placeholder="Message" value={bcForm.message} onChange={(e) => setBcForm({ ...bcForm, message: e.target.value })} />
            </div>
            <button type="submit" className="btn btn-primary btn-sm" style={{ marginTop: 12 }}>Send to All Active Farmers</button>
          </form>

          {rtStatus && (
            <div className="card">
              <h2 style={{ margin: '0 0 12px', color: 'var(--color-primary)', fontSize: '1.08rem' }}>Real-Time WebSocket &amp; Consultation Monitor</h2>
              <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8 }}>
                <span className="badge badge-healthy">WS: {rtStatus.websocket_status}</span>
                <span className="badge badge-info">Online Experts: {rtStatus.online_experts}</span>
                <span className="badge badge-warning">Busy Experts: {rtStatus.busy_experts}</span>
                <span className="badge badge-neutral">Active Chats: {rtStatus.active_consultations}</span>
                <span className="badge badge-neutral">Waiting Requests: {rtStatus.waiting_consultations}</span>
                <span className="badge badge-neutral">Connected Users: {rtStatus.connected_users}</span>
                <span className={`badge ${rtStatus.failed_deliveries > 0 ? 'badge-diseased' : 'badge-healthy'}`}>Failed Deliveries: {rtStatus.failed_deliveries}</span>
                <span className={`badge ${rtStatus.open_chat_reports > 0 ? 'badge-warning' : 'badge-neutral'}`}>Open Chat Reports: {rtStatus.open_chat_reports}</span>
              </div>
            </div>
          )}

          {chatReports.length > 0 && (
            <div className="card">
              <h2 style={{ margin: '0 0 12px', color: 'var(--color-primary)', fontSize: '1.08rem' }}>Reported Conversations</h2>
              <div className="table-scroll">
                <table className="data-table">
                  <thead><tr><th>ID</th><th>Consult</th><th>Reason</th><th>Status</th><th>Action</th></tr></thead>
                  <tbody>
                    {chatReports.map((r) => (
                      <tr key={r.id}>
                        <td>#{r.id}</td>
                        <td>#{r.consultation_id}</td>
                        <td>{r.reason}</td>
                        <td><span className="badge badge-warning">{r.status}</span></td>
                        <td><button type="button" className="btn btn-outline btn-sm" onClick={() => api.adminUpdateChatReport(r.id, 'reviewed').then(loadAll)}>Mark Reviewed</button></td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}
        </div>
      )}

      {tab === 'moderation' && (
        <div className="card">
          <h2 style={{ margin: '0 0 14px', color: 'var(--color-primary)', fontSize: '1.08rem' }}>Community Moderation Queue</h2>
          <div className="table-scroll">
            <table className="data-table">
              <thead><tr><th>ID</th><th>Title</th><th>Author</th><th>Reports</th><th>Status</th><th>Action</th></tr></thead>
              <tbody>
                {(analytics?.moderation_queue || []).map((p) => (
                  <tr key={p.id}>
                    <td>#{p.id}</td>
                    <td><strong>{p.title}</strong></td>
                    <td>{p.author_name}</td>
                    <td>{p.report_count}</td>
                    <td><span className={`badge ${p.status === 'active' ? 'badge-healthy' : p.status === 'flagged' ? 'badge-warning' : 'badge-diseased'}`}>{p.status}</span></td>
                    <td>
                      <div style={{ display: 'flex', gap: 6 }}>
                        <button type="button" className="btn btn-secondary btn-sm" onClick={() => api.moderatePost(p.id, 'active').then(loadAll)}>Approve</button>
                        <button type="button" className="btn btn-danger btn-sm" onClick={() => api.moderatePost(p.id, 'removed').then(loadAll)}>Remove</button>
                      </div>
                    </td>
                  </tr>
                ))}
                {(!analytics?.moderation_queue?.length) && (
                  <tr><td colSpan={6} style={{ color: 'var(--color-text-muted)' }}>No community posts in queue.</td></tr>
                )}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {tab === 'users' && (
        <div className="card">
          <form onSubmit={handleSearchUsers} style={{ display: 'flex', gap: 10, marginBottom: 16, flexWrap: 'wrap' }}>
            <input
              type="text"
              className="input"
              style={{ flex: '1 1 240px' }}
              placeholder="Search name, email, or location..."
              value={userSearch}
              onChange={(e) => setUserSearch(e.target.value)}
            />
            <button type="submit" className="btn btn-primary btn-sm">Search</button>
          </form>

          <div className="table-scroll">
            <table className="data-table">
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Name</th>
                  <th>Email</th>
                  <th>Role</th>
                  <th>Lang</th>
                  <th>Scans</th>
                  <th>Status</th>
                  <th>Action</th>
                </tr>
              </thead>
              <tbody>
                {users.map((u) => (
                  <tr key={u.id}>
                    <td>#{u.id}</td>
                    <td><strong>{u.name}</strong></td>
                    <td>{u.email}</td>
                    <td><span className={`badge ${u.role === 'admin' ? 'badge-info' : 'badge-neutral'}`}>{u.role}</span></td>
                    <td>{u.preferred_language}</td>
                    <td>{u.scan_count}</td>
                    <td>
                      <span className={`badge ${u.is_active ? 'badge-healthy' : 'badge-diseased'}`}>
                        {u.is_active ? t('adminActive') : t('adminSuspended')}
                      </span>
                    </td>
                    <td>
                      {u.id !== user.id && (
                        <div style={{ display: 'flex', gap: 6, flexWrap: 'wrap' }}>
                          <button
                            type="button"
                            className={`btn btn-sm ${u.is_active ? 'btn-danger' : 'btn-secondary'}`}
                            onClick={() => handleToggleUserStatus(u)}
                          >
                            {u.is_active ? <UserX size={14} /> : <UserCheck size={14} />}
                            <span>{u.is_active ? t('adminSuspendBtn') : t('adminReactivateBtn')}</span>
                          </button>
                          <button
                            type="button"
                            className="btn btn-outline btn-sm"
                            onClick={() => api.adminRevokeSessions(u.id).then(loadAll).catch((e) => setError(e.message))}
                            title="Force logout on all devices"
                          >
                            Revoke
                          </button>
                        </div>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {tab === 'scans' && (
        <div className="card">
          <div className="table-scroll">
            <table className="data-table">
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Photo</th>
                  <th>User</th>
                  <th>Crop</th>
                  <th>Disease / Status</th>
                  <th>Confidence</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                {scans.map((s) => (
                  <tr key={s.id}>
                    <td>#{s.id}</td>
                    <td>
                      <img
                        src={resolveMediaUrl(s.image_url)}
                        alt={s.crop_name || 'Scan'}
                        style={{ width: 44, height: 44, objectFit: 'cover', borderRadius: 8 }}
                      />
                    </td>
                    <td>{s.user_email}</td>
                    <td>{s.crop_name || '—'}</td>
                    <td>{s.disease_name || s.status}</td>
                    <td>{s.confidence_pct}%</td>
                    <td>
                      <div style={{ display: 'flex', gap: 6 }}>
                        <Link to={`/results/${s.id}`} className="btn btn-outline btn-sm">
                          <Eye size={14} />
                        </Link>
                        <button type="button" className="btn btn-danger btn-sm" onClick={() => handleDeleteScan(s.id)}>
                          <Trash2 size={14} />
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}
