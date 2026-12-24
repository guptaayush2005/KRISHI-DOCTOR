import { useEffect, useState } from 'react';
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
    <div style={{ position: 'relative' }}>
      <button
        type="button"
        onClick={handleOpen}
        aria-label="Notifications"
        style={{
          position: 'relative',
          width: 38,
          height: 38,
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

      {open && (
        <div
          className="card"
          style={{
            position: 'absolute',
            right: 0,
            top: 46,
            width: 'min(340px, 88vw)',
            maxHeight: 420,
            overflowY: 'auto',
            zIndex: 60,
            padding: 14,
            boxShadow: 'var(--shadow-lg)',
          }}
        >
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 10 }}>
            <strong style={{ color: 'var(--color-primary)', fontSize: '0.96rem' }}>
              {language === 'en' ? 'Notifications' : 'सूचनाएं'}
            </strong>
            <div style={{ display: 'flex', gap: 6 }}>
              <button
                type="button"
                className="btn btn-ghost btn-sm"
                style={{ padding: 6 }}
                onClick={() => setShowPrefs((v) => !v)}
                aria-label="Notification preferences"
              >
                <Settings size={15} />
              </button>
              <button
                type="button"
                className="btn btn-ghost btn-sm"
                style={{ padding: 6 }}
                onClick={() => setOpen(false)}
                aria-label="Close notifications"
              >
                <X size={15} />
              </button>
            </div>
          </div>

          {showPrefs && prefs ? (
            <div style={{ display: 'grid', gap: 8 }}>
              {Object.entries(prefLabels).map(([key, label]) => (
                <label
                  key={key}
                  style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', fontSize: '0.86rem', padding: '6px 4px', cursor: 'pointer' }}
                >
                  <span>{label}</span>
                  <input type="checkbox" checked={Boolean(prefs[key])} onChange={() => togglePref(key)} />
                </label>
              ))}
            </div>
          ) : items.length === 0 ? (
            <p style={{ margin: '12px 0', fontSize: '0.88rem', color: 'var(--color-text-muted)' }}>
              {language === 'en' ? 'No alerts right now.' : 'अभी कोई नई सूचना नहीं है।'}
            </p>
          ) : (
            <div style={{ display: 'grid', gap: 8 }}>
              {items.map((n) => (
                <div
                  key={n.id}
                  style={{
                    padding: 10,
                    borderRadius: 12,
                    background: n.is_read ? 'var(--color-surface-alt)' : 'var(--color-primary-soft)',
                    border: '1px solid var(--color-border)',
                  }}
                >
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', gap: 6 }}>
                    <strong style={{ fontSize: '0.86rem', color: 'var(--color-primary)' }}>{n.title}</strong>
                    {!n.is_read && (
                      <button
                        type="button"
                        onClick={() => handleMarkRead(n.id)}
                        style={{ border: 'none', background: 'none', cursor: 'pointer', color: 'var(--color-primary)', padding: 2 }}
                        title="Mark read"
                      >
                        <Check size={14} />
                      </button>
                    )}
                  </div>
                  <p style={{ margin: '4px 0 6px', fontSize: '0.8rem', color: 'var(--color-text-secondary)' }}>
                    {n.message}
                  </p>
                  {n.link_path && (
                    <Link to={n.link_path} onClick={() => setOpen(false)} style={{ fontSize: '0.78rem', fontWeight: 700, color: 'var(--color-primary)' }}>
                      {language === 'en' ? 'Open →' : 'देखें →'}
                    </Link>
                  )}
                </div>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
}
