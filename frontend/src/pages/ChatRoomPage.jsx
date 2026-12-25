import { useEffect, useRef, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { AlertTriangle, Check, CheckCheck, FileText, Flag, Image as ImgIcon, Mic, Send, Square, Star } from 'lucide-react';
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

export default function ChatRoomPage() {
  const { id } = useParams();
  const { user } = useAuth();
  const wsRef = useRef(null);
  const endRef = useRef(null);
  const mediaRecRef = useRef(null);
  const chunksRef = useRef([]);

  const [consult, setConsult] = useState(null);
  const [messages, setMessages] = useState([]);
  const [text, setText] = useState('');
  const [wsConnected, setWsConnected] = useState(false);
  const [peerTyping, setPeerTyping] = useState(false);
  const [recording, setRecording] = useState(false);
  const [rating, setRating] = useState(5);
  const [feedback, setFeedback] = useState('');
  const [error, setError] = useState('');

  const loadRoom = async () => {
    try {
      const [c, m] = await Promise.all([api.getLiveConsultation(id), api.listConsultationMessages(id)]);
      setConsult(c);
      setMessages(m.messages || []);
      api.markConsultationSeen(id).catch(() => {});
    } catch (err) {
      setError(err.message);
    }
  };

  useEffect(() => {
    loadRoom();
    let alive = true;
    let hb = null;
    const connect = () => {
      if (!alive) return;
      const ws = new WebSocket(api.wsUrl(`/ws/chat/${id}`));
      wsRef.current = ws;
      ws.onopen = () => {
        setWsConnected(true);
        ws.send(JSON.stringify({ event: 'seen' }));
        hb = setInterval(() => {
          if (ws.readyState === WebSocket.OPEN) ws.send(JSON.stringify({ event: 'heartbeat' }));
        }, 25000);
      };
      ws.onmessage = (ev) => {
        try {
          const data = JSON.parse(ev.data);
          if (data.event === 'message' && data.message) {
            setMessages((prev) => (prev.some((x) => x.id === data.message.id) ? prev : [...prev, data.message]));
            if (data.message.sender_user_id !== user?.id) {
              ws.send(JSON.stringify({ event: 'seen' }));
            }
          } else if (data.event === 'typing') {
            setPeerTyping(Boolean(data.is_typing));
          } else if (data.event === 'seen') {
            setMessages((prev) => prev.map((m) => (m.sender_user_id === user?.id ? { ...m, seen: true } : m)));
          } else if (data.event === 'status_change') {
            setConsult((prev) => (prev ? { ...prev, status: data.status } : prev));
          } else if (data.event === 'error' && data.detail) {
            setError(data.detail);
          }
        } catch {
          // ignore
        }
      };
      ws.onclose = () => {
        setWsConnected(false);
        if (hb) clearInterval(hb);
        if (alive) setTimeout(connect, 3500);
      };
    };
    connect();
    return () => {
      alive = false;
      if (hb) clearInterval(hb);
      wsRef.current?.close();
    };
  }, [id, user?.id]);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, peerTyping]);

  const sendText = async (e) => {
    e.preventDefault();
    const clean = text.trim();
    if (!clean) return;
    setText('');
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify({ event: 'message', content: clean }));
      wsRef.current.send(JSON.stringify({ event: 'typing', is_typing: false }));
    } else {
      const fd = new FormData();
      fd.append('msg_type', 'text');
      fd.append('content', clean);
      await api.sendConsultationMessage(id, fd).catch((err) => setError(err.message));
    }
  };

  const handleFileUpload = async (file, msgType) => {
    if (!file) return;
    setError('');
    try {
      const fd = new FormData();
      fd.append('msg_type', msgType);
      fd.append('file', file);
      await api.sendConsultationMessage(id, fd);
    } catch (err) {
      setError(err.message);
    }
  };

  const toggleVoiceRecord = async () => {
    if (recording && mediaRecRef.current) {
      mediaRecRef.current.stop();
      setRecording(false);
      return;
    }
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const mr = new MediaRecorder(stream);
      chunksRef.current = [];
      mr.ondataavailable = (ev) => {
        if (ev.data.size > 0) chunksRef.current.push(ev.data);
      };
      mr.onstop = () => {
        const blob = new Blob(chunksRef.current, { type: 'audio/webm' });
        stream.getTracks().forEach((t) => t.stop());
        const file = new File([blob], `voice-${Date.now()}.webm`, { type: 'audio/webm' });
        handleFileUpload(file, 'voice');
      };
      mediaRecRef.current = mr;
      mr.start();
      setRecording(true);
    } catch {
      setError('Microphone permission denied or unavailable.');
    }
  };

  const isClosed = consult && ['completed', 'cancelled', 'rejected', 'refund_pending', 'refunded'].includes(consult.status);
  const needsPayment = consult && Number(consult.total_payable_inr || 0) > 0 && consult.payment_status !== 'paid' && user?.role !== 'admin';

  return (
    <div className="container section" style={{ maxWidth: 920, paddingTop: 20 }}>
      <div className="card" style={{ marginBottom: 14, display: 'flex', flexWrap: 'wrap', justifyContent: 'space-between', alignItems: 'center', gap: 10 }}>
        <div>
          <strong style={{ color: 'var(--color-primary)', fontSize: '1.1rem' }}>
            {consult?.crop_name || `Consultation #${id}`}
          </strong>
          <div style={{ fontSize: '0.84rem', color: 'var(--color-text-muted)', display: 'flex', gap: 10, alignItems: 'center', flexWrap: 'wrap' }}>
            <span>Status: <strong>{STATUS_LABELS[consult?.status] || consult?.status || '...'}</strong></span>
            {consult?.total_payable_inr > 0 && (
              <span className={`badge ${consult.payment_status === 'paid' ? 'badge-healthy' : 'badge-warning'}`}>
                ₹{consult.total_payable_inr} • {consult.payment_status}
              </span>
            )}
            <span className={`badge ${wsConnected ? 'badge-healthy' : 'badge-warning'}`}>
              {wsConnected ? 'Live WS Connected' : 'Reconnecting...'}
            </span>
          </div>
        </div>
        <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
          {!isClosed && (
            <button type="button" className="btn btn-outline btn-sm" onClick={() => api.completeConsultation(id).then(loadRoom)}>
              Close / Complete
            </button>
          )}
          <button
            type="button"
            className="btn btn-ghost btn-sm"
            style={{ color: 'var(--color-danger)' }}
            onClick={() => {
              const reason = window.prompt('Describe why you are reporting this conversation:');
              if (reason && reason.length >= 4) api.reportConsultation(id, { reason }).catch(() => {});
            }}
          >
            <Flag size={14} /> Report
          </button>
          <Link to={user?.role === 'expert' ? '/expert/dashboard' : '/live-experts'} className="btn btn-ghost btn-sm">Back</Link>
        </div>
      </div>

      {error && <div className="alert alert-danger" style={{ marginBottom: 12 }}>{error}</div>}
      {needsPayment && !isClosed && (
        <div className="alert alert-warning" style={{ marginBottom: 12, justifyContent: 'space-between', flexWrap: 'wrap', alignItems: 'center' }}>
          <span style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
            <AlertTriangle size={18} style={{ flexShrink: 0 }} />
            <span>Payment of <strong>₹{consult.total_payable_inr}</strong> is pending. Complete payment before chatting with the expert.</span>
          </span>
          <Link to="/live-experts" className="btn btn-primary btn-sm">Complete Payment</Link>
        </div>
      )}

      <div className="chat-shell">
        <div className="chat-messages">
          {messages.map((m) => {
            const mine = m.sender_user_id === user?.id;
            return (
              <div key={m.id} className={`chat-bubble ${mine ? 'chat-bubble-user' : 'chat-bubble-bot'}`}>
                <div style={{ fontSize: '0.72rem', opacity: 0.78, marginBottom: 3, textTransform: 'capitalize' }}>
                  {m.sender_role}
                </div>
                {m.msg_type === 'image' && m.attachment_url && (
                  <img src={resolveMediaUrl(m.attachment_url)} alt="attachment" style={{ maxHeight: 240, borderRadius: 10, marginBottom: 6 }} />
                )}
                {m.msg_type === 'pdf' && m.attachment_url && (
                  <a href={resolveMediaUrl(m.attachment_url)} target="_blank" rel="noopener noreferrer" style={{ display: 'inline-flex', alignItems: 'center', gap: 6, color: mine ? '#dcfce7' : 'var(--color-primary)', fontWeight: 700, textDecoration: 'underline', marginBottom: 4 }}>
                    <FileText size={15} /> {m.attachment_name || 'Document.pdf'}
                  </a>
                )}
                {m.msg_type === 'voice' && m.attachment_url && (
                  <audio controls src={resolveMediaUrl(m.attachment_url)} style={{ maxWidth: '100%', height: 34 }} />
                )}
                {m.content && <div>{m.content}</div>}
                <div style={{ display: 'flex', justifyContent: 'flex-end', alignItems: 'center', gap: 4, fontSize: '0.7rem', opacity: 0.75, marginTop: 4 }}>
                  <span>{String(m.created_at || '').slice(11, 16)}</span>
                  {mine && (m.seen ? <CheckCheck size={13} /> : <Check size={13} />)}
                </div>
              </div>
            );
          })}
          {peerTyping && <div style={{ fontSize: '0.82rem', color: 'var(--color-text-muted)' }}>Typing...</div>}
          <div ref={endRef} />
        </div>

        {needsPayment && !isClosed ? (
          <div style={{ padding: 14, background: '#fefce8', borderTop: '1px solid #fde047', fontSize: '0.88rem', color: 'var(--color-text-secondary)' }}>
            Chat unlocks automatically once payment of <strong>₹{consult.total_payable_inr}</strong> is verified and the expert accepts.
          </div>
        ) : !isClosed ? (
          <form className="chat-composer" onSubmit={sendText}>
            <label className="btn btn-ghost btn-sm" style={{ padding: 8, cursor: 'pointer' }} title="Send Image">
              <ImgIcon size={18} />
              <input type="file" accept="image/jpeg,image/png,image/webp" className="sr-only" onChange={(e) => handleFileUpload(e.target.files?.[0], 'image')} />
            </label>
            <label className="btn btn-ghost btn-sm" style={{ padding: 8, cursor: 'pointer' }} title="Send PDF">
              <FileText size={18} />
              <input type="file" accept="application/pdf,.pdf" className="sr-only" onChange={(e) => handleFileUpload(e.target.files?.[0], 'pdf')} />
            </label>
            <button type="button" className={`btn btn-sm ${recording ? 'btn-danger' : 'btn-ghost'}`} style={{ padding: 8 }} onClick={toggleVoiceRecord} title="Record voice message">
              {recording ? <Square size={17} /> : <Mic size={18} />}
            </button>
            <input
              className="input"
              style={{ flex: 1, minWidth: 0 }}
              placeholder="Type your message..."
              value={text}
              onChange={(e) => {
                setText(e.target.value);
                if (wsRef.current?.readyState === WebSocket.OPEN) {
                  wsRef.current.send(JSON.stringify({ event: 'typing', is_typing: e.target.value.length > 0 }));
                }
              }}
            />
            <button type="submit" className="btn btn-primary" disabled={!text.trim()}>
              <Send size={17} />
            </button>
          </form>
        ) : (
          <div style={{ padding: 14, background: 'var(--color-surface-alt)', borderTop: '1px solid var(--color-border)' }}>
            {user?.role === 'user' && !consult?.farmer_rating ? (
              <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8, alignItems: 'center' }}>
                <span style={{ fontWeight: 700, fontSize: '0.88rem' }}>Rate Consultation:</span>
                {[1, 2, 3, 4, 5].map((n) => (
                  <button key={n} type="button" onClick={() => setRating(n)} style={{ border: 'none', background: 'none', cursor: 'pointer', color: n <= rating ? '#eab308' : '#cbd5e1' }}>
                    <Star size={18} fill={n <= rating ? '#eab308' : 'none'} />
                  </button>
                ))}
                <input className="input" style={{ flex: '1 1 180px' }} placeholder="Optional feedback..." value={feedback} onChange={(e) => setFeedback(e.target.value)} />
                <button type="button" className="btn btn-primary btn-sm" onClick={() => api.submitConsultationFeedback(id, { rating, feedback }).then(loadRoom)}>Submit</button>
              </div>
            ) : (
              <div style={{ fontSize: '0.88rem', color: 'var(--color-text-secondary)' }}>
                Consultation closed.{consult?.farmer_rating ? ` Farmer rating: ${consult.farmer_rating}/5` : ''}
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
