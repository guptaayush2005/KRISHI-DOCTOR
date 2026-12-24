import { useState } from 'react';
import { Navigate, useNavigate } from 'react-router-dom';
import { AlertTriangle, CheckCircle2, LogOut, Save, Trash2, User } from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { useLanguage } from '../context/LanguageContext';
import { api } from '../services/api';

export default function ProfilePage() {
  const { user, loading, updateProfile, logout } = useAuth();
  const { languages, t } = useLanguage();
  const navigate = useNavigate();

  const [name, setName] = useState(user?.name || '');
  const [location, setLocation] = useState(user?.location || '');
  const [phone, setPhone] = useState(user?.phone || '');
  const [preferredLanguage, setPreferredLanguage] = useState(user?.preferred_language || 'hi');
  const [saving, setSaving] = useState(false);
  const [savedMsg, setSavedMsg] = useState('');
  const [error, setError] = useState('');
  const [delPwd, setDelPwd] = useState('');
  const [delConfirm, setDelConfirm] = useState('');
  const [showDelete, setShowDelete] = useState(false);

  if (loading) {
    return (
      <div className="container section" style={{ maxWidth: 620 }}>
        <div className="skeleton" style={{ height: 260 }} />
      </div>
    );
  }

  if (!user) return <Navigate to="/auth" replace />;

  const handleSave = async (e) => {
    e.preventDefault();
    setSaving(true);
    setSavedMsg('');
    setError('');
    try {
      await updateProfile({
        name,
        location,
        phone,
        preferred_language: preferredLanguage,
      });
      setSavedMsg(t('profileSavedMsg'));
    } catch (err) {
      setError(err.message || 'Could not update profile.');
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="container section" style={{ maxWidth: 640 }}>
      <div className="card">
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 12, marginBottom: 20 }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
            <span className="icon-box" style={{ marginBottom: 0, width: 52, height: 52 }}>
              <User size={26} />
            </span>
            <div>
              <h1 style={{ margin: 0, fontSize: '1.4rem', color: 'var(--color-primary)' }}>
                {t('profileTitle')}
              </h1>
              <span style={{ fontSize: '0.88rem', color: 'var(--color-text-muted)' }}>
                {user.email}
              </span>
            </div>
          </div>

          <button
            type="button"
            className="btn btn-danger btn-sm"
            onClick={() => {
              logout();
              navigate('/');
            }}
          >
            <LogOut size={16} />
            <span>{t('navLogout')}</span>
          </button>
        </div>

        {savedMsg && (
          <div className="alert alert-success" style={{ marginBottom: 16 }}>
            <CheckCircle2 size={18} />
            <span>{savedMsg}</span>
          </div>
        )}
        {error && <div className="alert alert-danger" style={{ marginBottom: 16 }}>{error}</div>}

        <form onSubmit={handleSave}>
          <div className="field">
            <label htmlFor="prof-name">{t('authName')}</label>
            <input
              id="prof-name"
              type="text"
              className="input"
              required
              value={name}
              onChange={(e) => setName(e.target.value)}
            />
          </div>

          <div className="field">
            <label htmlFor="prof-lang">{t('profileLangLabel')}</label>
            <select
              id="prof-lang"
              className="select"
              value={preferredLanguage}
              onChange={(e) => setPreferredLanguage(e.target.value)}
            >
              {languages.map((l) => (
                <option key={l.code} value={l.code}>
                  {l.native} ({l.name})
                </option>
              ))}
            </select>
          </div>

          <div className="field">
            <label htmlFor="prof-location">{t('authLocation')}</label>
            <input
              id="prof-location"
              type="text"
              className="input"
              value={location}
              onChange={(e) => setLocation(e.target.value)}
            />
          </div>

          <div className="field">
            <label htmlFor="prof-phone">{t('authPhone')}</label>
            <input
              id="prof-phone"
              type="tel"
              className="input"
              value={phone}
              onChange={(e) => setPhone(e.target.value)}
            />
          </div>

          <button type="submit" className="btn btn-primary btn-lg" disabled={saving}>
            <Save size={18} />
            <span>{t('profileSaveBtn')}</span>
          </button>
        </form>

        <hr style={{ border: 'none', borderTop: '1px solid var(--color-border)', margin: '28px 0 20px' }} />

        <div>
          <button type="button" className="btn btn-danger btn-sm" onClick={() => setShowDelete((v) => !v)}>
            <Trash2 size={15} />
            <span>Delete My Account &amp; Data</span>
          </button>

          {showDelete && (
            <div className="alert alert-danger" style={{ flexDirection: 'column', marginTop: 12 }}>
              <strong style={{ display: 'flex', alignItems: 'center', gap: 6 }}>
                <AlertTriangle size={16} /> Permanent Account Deletion
              </strong>
              <p style={{ margin: '4px 0 8px', fontSize: '0.86rem' }}>
                This permanently deletes your profile, saved scans, uploaded leaf photos, soil reports, farms, and consultations. Type <strong>DELETE</strong> to confirm.
              </p>
              {user.auth_provider === 'local' && (
                <input type="password" className="input" placeholder="Confirm password" value={delPwd} onChange={(e) => setDelPwd(e.target.value)} style={{ marginBottom: 8 }} />
              )}
              <input type="text" className="input" placeholder="Type DELETE" value={delConfirm} onChange={(e) => setDelConfirm(e.target.value)} style={{ marginBottom: 8 }} />
              <button
                type="button"
                className="btn btn-danger btn-sm"
                disabled={delConfirm !== 'DELETE'}
                onClick={async () => {
                  try {
                    await api.deleteMyAccount({ password: delPwd || undefined, confirm_text: delConfirm });
                    logout();
                    navigate('/');
                  } catch (err) {
                    setError(err.message);
                  }
                }}
              >
                Permanently Delete Account
              </button>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
