import { createContext, useContext, useEffect, useState } from 'react';
import { api, getStoredToken, setStoredToken } from '../services/api';
import { useLanguage } from './LanguageContext';

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const { setLanguage } = useLanguage();
  const [user, setUser] = useState(null);
  const [sessionAlert, setSessionAlert] = useState('');
  const [loading, setLoading] = useState(() => Boolean(getStoredToken()));

  const verifySession = () => {
    const token = getStoredToken();
    if (!token) {
      setLoading(false);
      return Promise.resolve();
    }
    return api
      .me()
      .then((u) => {
        setUser(u);
        setSessionAlert('');
        if (u?.preferred_language) {
          setLanguage(u.preferred_language);
        }
      })
      .catch((err) => {
        if (err.status === 401 || err.status === 403) {
          setStoredToken('');
          setUser(null);
        }
      })
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    verifySession();
    const onInvalid = (ev) => {
      setStoredToken('');
      setUser(null);
      setSessionAlert(ev?.detail?.message || 'Session expired or revoked by administrator. Please sign in again.');
    };
    window.addEventListener('krishi:session-invalidated', onInvalid);
    return () => window.removeEventListener('krishi:session-invalidated', onInvalid);
  }, []);

  const login = async (email, password) => {
    const data = await api.login({ email, password });
    setStoredToken(data.access_token);
    setUser(data.user);
    if (data.user?.preferred_language) setLanguage(data.user.preferred_language);
    return data.user;
  };

  const register = async (payload) => {
    const data = await api.register(payload);
    setStoredToken(data.access_token);
    setUser(data.user);
    if (data.user?.preferred_language) setLanguage(data.user.preferred_language);
    return data.user;
  };

  const loginWithGoogle = async (credential, preferredLanguage) => {
    const data = await api.googleAuth(credential, preferredLanguage);
    setStoredToken(data.access_token);
    setUser(data.user);
    if (data.user?.preferred_language) setLanguage(data.user.preferred_language);
    return data.user;
  };

  const updateProfile = async (payload) => {
    const updated = await api.updateProfile(payload);
    setUser(updated);
    if (updated?.preferred_language) setLanguage(updated.preferred_language);
    return updated;
  };

  const logout = () => {
    setStoredToken('');
    setUser(null);
  };

  return (
    <AuthContext.Provider
      value={{ user, loading, sessionAlert, clearSessionAlert: () => setSessionAlert(''), verifySession, login, register, loginWithGoogle, updateProfile, logout }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error('useAuth must be used within AuthProvider');
  return ctx;
}
