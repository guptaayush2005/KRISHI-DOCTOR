import { useEffect, useRef, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { AlertCircle, Leaf } from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { useLanguage } from '../context/LanguageContext';

const GOOGLE_CLIENT_ID = (import.meta.env.VITE_GOOGLE_CLIENT_ID || '').trim();

export default function AuthPage() {
  const { login, register, loginWithGoogle, sessionAlert, clearSessionAlert } = useAuth();
  const { language, t } = useLanguage();
  const navigate = useNavigate();
  const googleBtnRef = useRef(null);

  const [mode, setMode] = useState('login');
  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [location, setLocation] = useState('');
  const [phone, setPhone] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    if (!GOOGLE_CLIENT_ID || !googleBtnRef.current) return;
    const initGis = () => {
      if (!window.google?.accounts?.id || !googleBtnRef.current) return;
      window.google.accounts.id.initialize({
        client_id: GOOGLE_CLIENT_ID,
        callback: async (response) => {
          try {
            setError('');
            await loginWithGoogle(response.credential, language);
            navigate('/dashboard');
          } catch (err) {
            setError(err.message || 'Google sign-in failed.');
          }
        },
      });
      window.google.accounts.id.renderButton(googleBtnRef.current, {
        theme: 'outline',
        size: 'large',
        width: 320,
      });
    };

    if (!document.getElementById('google-gis-script')) {
      const s = document.createElement('script');
      s.id = 'google-gis-script';
      s.src = 'https://accounts.google.com/gsi/client';
      s.async = true;
      s.onload = initGis;
      document.head.appendChild(s);
    } else {
      initGis();
    }
  }, [language]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setSubmitting(true);
    try {
      clearSessionAlert?.();
      if (mode === 'login') {
        const loggedUser = await login(email, password);
        if (loggedUser?.role === 'admin') {
          navigate('/admin');
          return;
        }
        if (loggedUser?.role === 'expert') {
          navigate('/expert/dashboard');
          return;
        }
      } else {
        await register({
          name,
          email,
          password,
          preferred_language: language,
          location,
          phone,
        });
      }
      navigate('/dashboard');
    } catch (err) {
      setError(err.message || 'Authentication failed.');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="container section" style={{ maxWidth: 460 }}>
      <div className="card" style={{ padding: 28 }}>
        <div style={{ textAlign: 'center', marginBottom: 22 }}>
          <span
            className="brand-mark"
            style={{ width: 52, height: 52, borderRadius: 16, margin: '0 auto 12px' }}
          >
            <Leaf size={26} />
          </span>
          <h1 style={{ margin: '0 0 6px', fontSize: '1.45rem', color: 'var(--color-primary)' }}>
            {mode === 'login' ? t('authLoginTitle') : t('authRegisterTitle')}
          </h1>
        </div>

        {sessionAlert && (
          <div className="alert alert-warning" style={{ marginBottom: 16 }}>
            <AlertCircle size={18} style={{ flexShrink: 0 }} />
            <span>{sessionAlert}</span>
          </div>
        )}

        {error && (
          <div className="alert alert-danger" style={{ marginBottom: 16 }}>
            <AlertCircle size={18} style={{ flexShrink: 0 }} />
            <span>{error}</span>
          </div>
        )}

        <form onSubmit={handleSubmit}>
          {mode === 'register' && (
            <div className="field">
              <label htmlFor="auth-name">{t('authName')}</label>
              <input
                id="auth-name"
                type="text"
                className="input"
                required
                minLength={2}
                value={name}
                onChange={(e) => setName(e.target.value)}
              />
            </div>
          )}

          <div className="field">
            <label htmlFor="auth-email">{mode === 'login' ? (language !== 'en' ? 'ईमेल या एडमिन आईडी (Email / Admin ID)' : 'Email or Admin ID') : t('authEmail')}</label>
            <input
              id="auth-email"
              type={mode === 'login' ? 'text' : 'email'}
              className="input"
              required
              autoComplete="username"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
            />
          </div>

          <div className="field">
            <label htmlFor="auth-password">{t('authPassword')}</label>
            <input
              id="auth-password"
              type="password"
              className="input"
              required
              minLength={6}
              autoComplete={mode === 'login' ? 'current-password' : 'new-password'}
              value={password}
              onChange={(e) => setPassword(e.target.value)}
            />
          </div>

          {mode === 'register' && (
            <>
              <div className="field">
                <label htmlFor="auth-location">{t('authLocation')}</label>
                <input
                  id="auth-location"
                  type="text"
                  className="input"
                  value={location}
                  onChange={(e) => setLocation(e.target.value)}
                />
              </div>
              <div className="field">
                <label htmlFor="auth-phone">{t('authPhone')}</label>
                <input
                  id="auth-phone"
                  type="tel"
                  className="input"
                  value={phone}
                  onChange={(e) => setPhone(e.target.value)}
                />
              </div>
            </>
          )}

          <button type="submit" className="btn btn-primary btn-block btn-lg" disabled={submitting}>
            {mode === 'login' ? t('authLoginBtn') : t('authRegisterBtn')}
          </button>
        </form>

        <div style={{ margin: '18px 0', textAlign: 'center', fontSize: '0.85rem', color: 'var(--color-text-muted)' }}>
          {GOOGLE_CLIENT_ID ? (
            <div ref={googleBtnRef} style={{ display: 'flex', justifyContent: 'center' }} />
          ) : (
            <div className="alert alert-info" style={{ fontSize: '0.82rem', textAlign: 'left' }}>
              {t('authGoogleNote')}
            </div>
          )}
        </div>

        <p style={{ margin: 0, textAlign: 'center', fontSize: '0.92rem', color: 'var(--color-text-secondary)' }}>
          {mode === 'login' ? t('authNoAccount') : t('authHaveAccount')}{' '}
          <button
            type="button"
            onClick={() => {
              setMode(mode === 'login' ? 'register' : 'login');
              setError('');
            }}
            style={{
              border: 'none',
              background: 'none',
              color: 'var(--color-primary)',
              fontWeight: 700,
              cursor: 'pointer',
              padding: 0,
            }}
          >
            {mode === 'login' ? t('authRegisterBtn') : t('authLoginBtn')}
          </button>
        </p>

        <div style={{ marginTop: 14, paddingTop: 12, borderTop: '1px solid var(--color-border)', textAlign: 'center', fontSize: '0.86rem' }}>
          <Link to="/expert/auth" style={{ color: 'var(--color-primary)', fontWeight: 700 }}>
            {language !== 'en' ? 'कृषि विशेषज्ञ पंजीकरण / लॉगिन →' : 'Register / Login as Agriculture Expert →'}
          </Link>
        </div>
      </div>
    </div>
  );
}
