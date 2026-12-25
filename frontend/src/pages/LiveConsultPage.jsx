import { useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { AlertCircle, Bookmark, BookmarkCheck, CheckCircle2, GraduationCap, IndianRupee, MessageSquare, ShieldCheck } from 'lucide-react';
import { api, resolveMediaUrl } from '../services/api';
import { useAuth } from '../context/AuthContext';
import { useLanguage } from '../context/LanguageContext';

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

export default function LiveConsultPage() {
  const { user } = useAuth();
  const { language } = useLanguage();
  const hi = language !== 'en';
  const navigate = useNavigate();

  const [tab, setTab] = useState('experts');
  const [experts, setExperts] = useState([]);
  const [consults, setConsults] = useState([]);
  const [payConfig, setPayConfig] = useState(null);
  const [filterAvail, setFilterAvail] = useState('');
  const [selectedExpert, setSelectedExpert] = useState(null);
  const [cropName, setCropName] = useState('');
  const [question, setQuestion] = useState('');
  const [photo, setPhoto] = useState(null);
  const [pendingBooking, setPendingBooking] = useState(null);
  const [error, setError] = useState('');
  const [notice, setNotice] = useState('');
  const [busy, setBusy] = useState(false);

  const loadExperts = () =>
    api.expertNetwork({ availability: filterAvail }).then((r) => setExperts(r.experts || [])).catch(() => {});

  const loadConsults = () => {
    if (!user) return;
    api.listLiveConsultations().then((r) => setConsults(r.consultations || [])).catch(() => {});
  };

  useEffect(() => {
    api.paymentConfig().then(setPayConfig).catch(() => {});
  }, []);

  useEffect(() => {
    loadExperts();
    const timer = setInterval(loadExperts, 20000);
    return () => clearInterval(timer);
  }, [filterAvail]);

  useEffect(() => {
    loadConsults();
  }, [user]);

  const computePreviewFee = (fee) => {
    const f = Number(fee || 0);
    if (f <= 0) return { fee: 0, platform: 0, total: 0 };
    const pct = Number(payConfig?.commission_percent ?? 10);
    const fixed = Number(payConfig?.fixed_fee_inr ?? 0);
    const platform = Math.round(f * (pct / 100)) + fixed;
    return { fee: f, platform, total: f + platform };
  };

  const handleBook = async (e) => {
    e.preventDefault();
    if (!user) {
      navigate('/auth');
      return;
    }
    setBusy(true);
    setError('');
    setNotice('');
    try {
      const fd = new FormData();
      fd.append('crop_name', cropName);
      fd.append('question', question);
      if (photo) fd.append('file', photo);

      if (selectedExpert?.id) {
        fd.append('expert_id', String(selectedExpert.id));
        const res = await api.bookPaidConsultation(fd);
        if (res.payment && res.consultation?.total_payable_inr > 0) {
          setPendingBooking(res);
          setNotice('Booking created! Review the fee breakdown below to complete payment.');
          setTimeout(() => {
            document.getElementById('payment-checkout-box')?.scrollIntoView({ behavior: 'smooth', block: 'center' });
          }, 80);
        } else {
          navigate(`/chat/${res.consultation.id}`);
        }
      } else {
        const created = await api.createLiveConsultation(fd);
        navigate(`/chat/${created.id}`);
      }
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  };

  const handleConfirmSandboxPayment = async () => {
    if (!pendingBooking?.payment || !pendingBooking?.consultation) return;
    setBusy(true);
    setError('');
    try {
      const fakeTxn = `sbx_pay_${Date.now()}`;
      const res = await api.verifyConsultationPayment(pendingBooking.consultation.id, {
        order_id: pendingBooking.payment.order_id,
        payment_id: fakeTxn,
        sandbox_simulate: true,
      });
      setPendingBooking(null);
      setNotice('Payment verified (Sandbox). Request sent to the expert!');
      loadConsults();
      navigate(`/chat/${res.consultation.id}`);
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  };

  const handleFailSandboxPayment = async () => {
    if (!pendingBooking?.payment || !pendingBooking?.consultation) return;
    setBusy(true);
    setError('');
    try {
      await api.failConsultationPayment(pendingBooking.consultation.id, {
        order_id: pendingBooking.payment.order_id,
        reason: 'Cancelled by farmer in sandbox test',
      });
      setError('Payment marked failed. You can retry booking safely.');
      setPendingBooking(null);
      loadConsults();
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  };

  const preview = computePreviewFee(selectedExpert?.consultation_fee_inr);

  return (
    <div className="container section">
      <div style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'space-between', alignItems: 'center', gap: 12, marginBottom: 22 }}>
        <div>
          <span className="section-eyebrow"><ShieldCheck size={14} /> {hi ? 'सत्यापित विशेषज्ञ नेटवर्क' : 'Verified Expert Network'}</span>
          <h1 className="section-title" style={{ textAlign: 'left', margin: 0 }}>
            {hi ? 'कृषि विशेषज्ञ से बात करें' : 'Talk to Agriculture Expert'}
          </h1>
        </div>
        <Link to="/expert/auth" className="btn btn-outline btn-sm">
          <GraduationCap size={16} />
          <span>{hi ? 'विशेषज्ञ पंजीकरण / लॉगिन' : 'Register / Login as Expert'}</span>
        </Link>
      </div>

      {payConfig && !payConfig.live_payments_active && (
        <div className="alert alert-info" style={{ marginBottom: 16 }}>
          <AlertCircle size={18} style={{ flexShrink: 0 }} />
          <span>{hi ? 'टेस्ट मोड चालू है — अभी कोई वास्तविक पैसा नहीं कटेगा।' : 'Test mode active — no real money is charged.'}</span>
        </div>
      )}

      <div className="tabs" style={{ maxWidth: 440, marginBottom: 20 }}>
        <button type="button" className={`tab-btn${tab === 'experts' ? ' active' : ''}`} onClick={() => setTab('experts')}>
          {hi ? 'विशेषज्ञ खोजें' : 'Find Experts'} ({experts.length})
        </button>
        <button type="button" className={`tab-btn${tab === 'chats' ? ' active' : ''}`} onClick={() => setTab('chats')}>
          {hi ? 'मेरी बातचीत' : 'My Consultations'} ({consults.length})
        </button>
      </div>

      {notice && <div className="alert alert-success" style={{ marginBottom: 14 }}><CheckCircle2 size={18} /><span>{notice}</span></div>}
      {error && <div className="alert alert-danger" style={{ marginBottom: 14 }}>{error}</div>}

      {pendingBooking && (
        <div id="payment-checkout-box" className="card" style={{ marginBottom: 20, border: '2px solid var(--color-primary)', background: '#f0fdf4' }}>
          <h2 style={{ margin: '0 0 10px', color: 'var(--color-primary)', display: 'flex', alignItems: 'center', gap: 8 }}>
            <IndianRupee size={20} /> Complete Consultation Payment
          </h2>
          <div style={{ display: 'grid', gap: 6, fontSize: '0.94rem', marginBottom: 14 }}>
            <div>Expert Fee: <strong>₹{pendingBooking.fee_breakdown.consultation_fee_inr}</strong></div>
            <div>Platform Charge ({pendingBooking.payment.commission_percent}%): <strong>₹{pendingBooking.fee_breakdown.platform_fee_inr}</strong></div>
            <div style={{ fontSize: '1.1rem', color: 'var(--color-primary)' }}>
              Total Payable: <strong>₹{pendingBooking.fee_breakdown.total_payable_inr}</strong>
            </div>
            <div style={{ fontSize: '0.78rem', color: 'var(--color-text-muted)' }}>
              Order ID: {pendingBooking.payment.order_id} • Provider: {pendingBooking.payment.provider} ({pendingBooking.payment.mode})
            </div>
          </div>
          {pendingBooking.payment.provider === 'sandbox' ? (
            <div style={{ display: 'flex', gap: 10, flexWrap: 'wrap' }}>
              <button type="button" className="btn btn-primary" disabled={busy} onClick={handleConfirmSandboxPayment}>
                {busy ? 'Verifying...' : 'Confirm Test Payment (Sandbox)'}
              </button>
              <button type="button" className="btn btn-danger btn-sm" disabled={busy} onClick={handleFailSandboxPayment}>
                Simulate Payment Failure
              </button>
            </div>
          ) : (
            <p style={{ margin: 0, fontSize: '0.86rem', color: 'var(--color-text-secondary)' }}>
              Live Razorpay checkout order created ({pendingBooking.payment.order_id}). Complete payment securely and verify on backend.
            </p>
          )}
        </div>
      )}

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
                  ? 'अभी कोई विशेषज्ञ उपलब्ध नहीं है — आप नीचे अपना प्रश्न छोड़ सकते हैं।'
                  : 'No experts are available for this filter right now. You can submit your question below.'}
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
                  <div style={{ display: 'flex', gap: 6, flexWrap: 'wrap' }}>
                    <span className="badge badge-healthy">✓ Approved</span>
                    <span className="badge badge-info">{ex.consultation_fee_inr > 0 ? `Fee: ₹${ex.consultation_fee_inr}` : 'Free'}</span>
                  </div>
                  <div style={{ fontSize: '0.86rem', fontWeight: 600 }}>{ex.qualification}</div>
                  <div style={{ fontSize: '0.84rem', color: 'var(--color-text-secondary)' }}>{ex.specialization} • {ex.experience_years} yrs</div>
                  {(ex.district || ex.state) && <div style={{ fontSize: '0.78rem', color: 'var(--color-text-muted)' }}>{[ex.district, ex.state].filter(Boolean).join(', ')}</div>}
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
                    <span>{hi ? 'परामर्श बुक करें' : 'Book Consultation'}</span>
                  </button>
                </div>
              ))}
            </div>
          )}

          <form id="consult-request-form" onSubmit={handleBook} className="card">
            <h2 style={{ margin: '0 0 12px', color: 'var(--color-primary)' }}>
              {selectedExpert ? `Book Consultation with ${selectedExpert.name}` : (hi ? 'परामर्श अनुरोध भेजें' : 'Request Expert Consultation')}
            </h2>
            {selectedExpert && (
              <div style={{ marginBottom: 14, padding: 12, borderRadius: 12, background: '#f0fdf4', border: '1px solid #bbf7d0', fontSize: '0.88rem' }}>
                <div><strong>Consultation Fee:</strong> ₹{preview.fee}</div>
                {preview.fee > 0 && (
                  <>
                    <div><strong>Platform Charge ({payConfig?.commission_percent ?? 10}%):</strong> ₹{preview.platform}</div>
                    <div style={{ fontSize: '1rem', color: 'var(--color-primary)', marginTop: 4 }}><strong>Final Payable Amount: ₹{preview.total}</strong></div>
                  </>
                )}
                <button type="button" className="btn btn-ghost btn-sm" style={{ marginTop: 6, paddingLeft: 0 }} onClick={() => setSelectedExpert(null)}>
                  Change / clear selected expert
                </button>
              </div>
            )}
            <div className="grid-2">
              <div className="field"><label>Crop Name *</label><input className="input" required value={cropName} onChange={(e) => setCropName(e.target.value)} /></div>
              <div className="field"><label>Crop Photograph (optional)</label><input className="input" type="file" accept="image/jpeg,image/png,image/webp" onChange={(e) => setPhoto(e.target.files?.[0] || null)} /></div>
            </div>
            <div className="field"><label>Describe Your Crop Problem *</label><textarea className="textarea" required value={question} onChange={(e) => setQuestion(e.target.value)} /></div>
            <button type="submit" className="btn btn-primary" disabled={busy}>
              {user ? (busy ? 'Processing...' : (selectedExpert && preview.total > 0 ? `Book & Pay ₹${preview.total}` : 'Book Consultation')) : 'Sign In to Book Consultation'}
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
              <div key={c.id} className="card card-hover" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 12, flexWrap: 'wrap' }}>
                <Link to={`/chat/${c.id}`} style={{ flex: '1 1 240px', color: 'inherit', textDecoration: 'none' }}>
                  <strong style={{ color: 'var(--color-primary)' }}>{c.crop_name}</strong>
                  <div style={{ fontSize: '0.86rem', color: 'var(--color-text-secondary)' }}>
                    {c.expert_name ? `Expert: ${c.expert_name}` : 'Waiting for available expert'} • {c.last_message}
                  </div>
                </Link>
                <div style={{ display: 'flex', gap: 8, alignItems: 'center', flexWrap: 'wrap' }}>
                  {c.total_payable_inr > 0 && <span className="badge badge-neutral">₹{c.total_payable_inr} ({c.payment_status})</span>}
                  <span className="badge badge-info">{STATUS_LABELS[c.status] || c.status}</span>
                  {c.unread_count > 0 && <span className="badge badge-diseased">{c.unread_count}</span>}
                  {c.status === 'pending_payment' && c.razorpay_order_id && payConfig?.provider === 'sandbox' ? (
                    <button
                      type="button"
                      className="btn btn-primary btn-sm"
                      onClick={() => {
                        setPendingBooking({
                          consultation: c,
                          fee_breakdown: {
                            consultation_fee_inr: c.consultation_fee_inr,
                            platform_fee_inr: c.platform_fee_inr,
                            total_payable_inr: c.total_payable_inr,
                          },
                          payment: {
                            order_id: c.razorpay_order_id,
                            provider: 'sandbox',
                            mode: payConfig.mode,
                            commission_percent: payConfig.commission_percent,
                          },
                        });
                        setTimeout(() => document.getElementById('payment-checkout-box')?.scrollIntoView({ behavior: 'smooth', block: 'center' }), 80);
                      }}
                    >
                      Pay ₹{c.total_payable_inr}
                    </button>
                  ) : (
                    <Link to={`/chat/${c.id}`} className="btn btn-outline btn-sm">Open</Link>
                  )}
                </div>
              </div>
            ))
          )}
        </div>
      )}
    </div>
  );
}
