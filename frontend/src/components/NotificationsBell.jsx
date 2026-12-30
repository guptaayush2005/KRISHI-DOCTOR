import { useEffect, useState } from 'react';
import { createPortal } from 'react-dom';
import { Link } from 'react-router-dom';
import { Bell, Check, Settings, X } from 'lucide-react';
import { api } from '../services/api';
import { useLanguage } from '../context/LanguageContext';

export default function NotificationsBell() {
  const { language } = useLanguage();
  const [open, setOpen] = useState(false);
  const [showPrefs, setShowPrefs] = useState(false);
  const [unread, setUnread] = useState(0);
  const [items, setItems] = useState([]);
  const [prefs, setPrefs] = useState(null);

  const refresh = async () => {
    try {
      await api.syncNotifications(language);
      const data = await api.listNotifications();
      setItems(data.notifications || []);
      setUnread(data.unread_count || 0);
    } catch {
      // silent
    }
  };

  useEffect(() => {
    refresh();
  }, [language]);

  const handleOpen = async () => {
    const next = !open;
    setOpen(next);
    if (next) {
      refresh();
      api.getNotifPrefs().then(setPrefs).catch(() => {});
    }
  };

  const handleMarkRead = async (id) => {
    try {
      await api.markNotificationRead(id);
      setItems((prev) => prev.map((it) => (it.id === id ? { ...it, is_read: true } : it)));
      setUnread((prev) => Math.max(0, prev - 1));
    } catch {
      // ignore
    }
  };

  const togglePref = async (key) => {
    if (!prefs) return;
    const updated = { ...prefs, [key]: !prefs[key] };
    setPrefs(updated);
    api.updateNotifPrefs(updated).catch(() => {});
  };

  const prefLabels =
    language === 'en'
      ? {
          weather_alerts: 'Weather Alerts',
          crop_reminders: 'Crop Monitoring Reminders',
          followup_scans: 'Follow-Up Scans',
          disease_precautions: 'Disease Precautions',
          seasonal_reminders: 'Seasonal Reminders',
        }
      : {
          weather_alerts: 'मौसम अलर्ट',
          crop_reminders: 'फसल निगरानी रिमाइंडर',
          followup_scans: 'फॉलो-अप स्कैन',
          disease_precautions: 'रोग सावधानियां',
          seasonal_reminders: 'मौसमी रिमाइंडर',
        };

  return (
    <div style={{ position: 'relative', flexShrink: 0 }}>
      <button
        type="button"
        onClick={handleOpen}
        aria-label="Notifications"
        style={{
          position: 'relative',
          width: 36,
          height: 36,
          borderRadius: 10,
          border: '1px solid var(--color-border)',
          background: '#fff',
          display: 'grid',
          placeItems: 'center',
          cursor: 'pointer',
          color: 'var(--color-primary)',
        }}
      >
        <Bell size={18} />
        {unread > 0 && (
          <span
            style={{
              position: 'absolute',
              top: -4,
              right: -4,
              minWidth: 18,
              height: 18,
              borderRadius: 999,
              background: 'var(--color-danger)',
              color: '#fff',
              fontSize: '0.68rem',
              fontWeight: 800,
              display: 'grid',
              placeItems: 'center',
              padding: '0 4px',
            }}
          >
            {unread}
          </span>
        )}
      </button>

      {open &&
        createPortal(
          <div
            onClick={() => setOpen(false)}
            style={{
              position: 'fixed',
              inset: 0,
              zIndex: 120,
              background: 'rgba(15, 23, 42, 0.28)',
              display: 'flex',
              alignItems: 'flex-start',
              justifyContent: 'flex-end',
              padding: 'calc(var(--nav-height) + env(safe-area-inset-top, 0px) + 8px) 12px 16px',
              boxSizing: 'border-box',
            }}
          >
            <div
              role="dialog"
              aria-label="Notifications"
              onClick={(e) => e.stopPropagation()}
              style={{
                width: 'min(400px, calc(100vw - 24px))',
                minWidth: 'min(280px, calc(100vw - 24px))',
                maxHeight: '72vh',
                overflowY: 'auto',
                background: '#fff',
                border: '1px solid var(--color-border)',
                borderRadius: 18,
                padding: 16,
                boxSizing: 'border-box',
                boxShadow: '0 20px 50px rgba(20, 83, 45, 0.22)',
              }}
            >
              <div
                style={{
                  display: 'flex',
                  justifyContent: 'space-between',
                  alignItems: 'center',
                  paddingBottom: 10,
                  marginBottom: 12,
                  borderBottom: '1px solid var(--color-border)',
                }}
              >
                <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                  <Bell size={18} color="var(--color-primary)" />
                  <strong style={{ color: 'var(--color-primary)', fontSize: '1rem' }}>
                    {language === 'en' ? 'Notifications' : 'सूचनाएं'}
                  </strong>
                  {unread > 0 && (
                    <span className="badge badge-diseased" style={{ fontSize: '0.7rem' }}>
                      {unread}
                    </span>
                  )}
                </div>
                <div style={{ display: 'flex', gap: 4 }}>
                  <button
                    type="button"
                    className="btn btn-ghost btn-sm"
                    style={{ padding: 6 }}
                    onClick={() => setShowPrefs((v) => !v)}
                    aria-label="Notification preferences"
                  >
                    <Settings size={16} />
                  </button>
                  <button
                    type="button"
                    className="btn btn-ghost btn-sm"
                    style={{ padding: 6 }}
                    onClick={() => setOpen(false)}
                    aria-label="Close notifications"
                  >
                    <X size={18} />
                  </button>
                </div>
              </div>

              {showPrefs && prefs ? (
                <div style={{ display: 'grid', gap: 8 }}>
                  {Object.entries(prefLabels).map(([key, label]) => (
                    <label
                      key={key}
                      style={{
                        display: 'flex',
                        justifyContent: 'space-between',
                        alignItems: 'center',
                        fontSize: '0.9rem',
                        padding: '8px 6px',
                        borderRadius: 10,
                        background: 'var(--color-surface-alt)',
                        cursor: 'pointer',
                      }}
                    >
                      <span>{label}</span>
                      <input type="checkbox" checked={Boolean(prefs[key])} onChange={() => togglePref(key)} />
                    </label>
                  ))}
                </div>
              ) : items.length === 0 ? (
                <p style={{ margin: '12px 0', fontSize: '0.9rem', color: 'var(--color-text-muted)', textAlign: 'center' }}>
                  {language === 'en' ? 'No alerts right now.' : 'अभी कोई नई सूचना नहीं है।'}
                </p>
              ) : (
                <div style={{ display: 'grid', gap: 10 }}>
                  {items.map((n) => (
                    <div
                      key={n.id}
                      style={{
                        padding: 12,
                        borderRadius: 14,
                        background: n.is_read ? 'var(--color-surface-alt)' : 'var(--color-primary-soft)',
                        border: `1px solid ${n.is_read ? 'var(--color-border)' : 'var(--color-primary-border)'}`,
                        borderLeft: `4px solid ${n.is_read ? 'var(--color-border-strong)' : 'var(--color-primary)'}`,
                      }}
                    >
                      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', gap: 8 }}>
                        <strong style={{ fontSize: '0.9rem', color: 'var(--color-primary)', lineHeight: 1.35 }}>
                          {n.title}
                        </strong>
                        {!n.is_read && (
                          <button
                            type="button"
                            onClick={() => handleMarkRead(n.id)}
                            style={{
                              border: 'none',
                              background: '#fff',
                              borderRadius: 8,
                              cursor: 'pointer',
                              color: 'var(--color-primary)',
                              padding: 4,
                              flexShrink: 0,
                            }}
                            title="Mark read"
                          >
                            <Check size={14} />
                          </button>
                        )}
                      </div>
                      <p style={{ margin: '6px 0 8px', fontSize: '0.84rem', color: 'var(--color-text-secondary)', lineHeight: 1.45 }}>
                        {n.message}
                      </p>
                      {n.link_path && (
                        <Link
                          to={n.link_path}
                          onClick={() => setOpen(false)}
                          className="btn btn-outline btn-sm"
                          style={{ padding: '4px 10px', fontSize: '0.78rem' }}
                        >
                          {language === 'en' ? 'Open →' : 'देखें →'}
                        </Link>
                      )}
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>,
          document.body
        )}
    </div>
  );
}
