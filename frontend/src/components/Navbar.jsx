import { useState } from 'react';
import { Link, NavLink } from 'react-router-dom';
import {
  ChevronDown,
  Globe,
  Leaf,
  LogOut,
  Menu,
  User,
  X,
  Home,
  ScanLine,
  MessageSquare,
  LayoutDashboard,
  Info,
  Mail,
  Shield,
  CloudSun,
  Landmark,
  MapPin,
  Users,
} from 'lucide-react';
import { useLanguage } from '../context/LanguageContext';
import { useAuth } from '../context/AuthContext';
import NotificationsBell from './NotificationsBell';

export default function Navbar() {
  const { language, setLanguage, languages, t } = useLanguage();
  const { user, logout, updateProfile } = useAuth();
  const [drawerOpen, setDrawerOpen] = useState(false);

  const handleLangChange = (e) => {
    const code = e.target.value;
    setLanguage(code);
    if (user) {
      updateProfile({ preferred_language: code }).catch(() => {});
    }
  };

  const hi = language === 'hi' || language === 'bho';
  const navItems = [
    { to: '/', label: t('navHome'), icon: Home, end: true },
    { to: '/scan', label: hi ? 'फसल डॉक्टर' : 'Scan', icon: ScanLine },
    { to: '/pests', label: hi ? 'कीट जांच' : 'Pests', icon: ScanLine },
    { to: '/nutrients', label: hi ? 'पोषण' : 'Nutrients', icon: CloudSun },
    { to: '/mandi', label: hi ? 'मंडी भाव' : 'Mandi', icon: CloudSun },
    { to: '/sahayata-kendra', label: hi ? 'योजनाएं' : 'Schemes', icon: Landmark },
    { to: '/nearby-stores', label: hi ? 'बीज-खाद' : 'Stores', icon: MapPin },
    { to: '/advisory', label: hi ? 'सलाह' : 'Advisory', icon: CloudSun },
    { to: '/radar', label: hi ? 'रडार' : 'Radar', icon: MapPin },
    { to: '/partners', label: hi ? 'FPO' : 'Partners', icon: Landmark },
    { to: '/community', label: hi ? 'समुदाय' : 'Community', icon: Users },
    { to: '/live-experts', label: hi ? 'विशेषज्ञ' : 'Experts', icon: Users },
    { to: '/assistant', label: hi ? 'AI डॉक्टर' : 'AI', icon: MessageSquare },
    { to: '/dashboard', label: hi ? 'हिस्ट्री' : 'History', icon: LayoutDashboard },
    ...(user?.role === 'expert' ? [{ to: '/expert/dashboard', label: hi ? 'विशेषज्ञ पैनल' : 'Expert Panel', icon: Shield }] : []),
    ...(user?.role === 'admin' ? [{ to: '/admin', label: t('navAdmin'), icon: Shield }] : []),
  ];

  return (
    <>
      <header className="navbar">
        <div className="container navbar-inner">
          <Link to="/" className="brand" onClick={() => setDrawerOpen(false)}>
            <span className="brand-mark" aria-hidden="true">
              <Leaf size={22} strokeWidth={2.4} />
            </span>
            <span className="brand-text">
              <span className="brand-name">{t('brandName')}</span>
              <span className="brand-tag">{t('brandTag')}</span>
            </span>
          </Link>

          <nav className="nav-links" aria-label="Main navigation">
            {navItems.map((item) => (
              <NavLink
                key={item.to}
                to={item.to}
                end={item.end}
                className={({ isActive }) => `nav-link${isActive ? ' active' : ''}`}
              >
                {item.label}
              </NavLink>
            ))}
          </nav>

          <div className="nav-actions">
            <NotificationsBell />
            <div className="lang-select-wrap">
              <Globe size={15} className="lang-select-icon" aria-hidden="true" />
              <label htmlFor="navbar-language" className="sr-only">
                Language
              </label>
              <select
                id="navbar-language"
                className="lang-select"
                value={language}
                onChange={handleLangChange}
                aria-label="Select language"
              >
                {languages.map((lang) => (
                  <option key={lang.code} value={lang.code}>
                    {lang.native}
                  </option>
                ))}
              </select>
              <ChevronDown size={14} className="lang-select-chevron" aria-hidden="true" />
            </div>

            {user ? (
              <Link to="/profile" className="btn btn-outline btn-sm nav-auth-btn">
                <User size={16} />
                <span>{user.name.split(' ')[0]}</span>
              </Link>
            ) : (
              <Link to="/auth" className="btn btn-primary btn-sm nav-auth-btn">
                {t('navLogin')}
              </Link>
            )}

            <button
              type="button"
              className="mobile-menu-btn"
              onClick={() => setDrawerOpen((prev) => !prev)}
              aria-label={drawerOpen ? 'Close menu' : 'Open menu'}
              aria-expanded={drawerOpen}
            >
              {drawerOpen ? <X size={20} /> : <Menu size={20} />}
            </button>
          </div>
        </div>
      </header>

      {drawerOpen && (
        <div
          className="mobile-drawer"
          role="dialog"
          aria-modal="true"
          onClick={(e) => {
            if (e.target === e.currentTarget) setDrawerOpen(false);
          }}
        >
          <div className="mobile-drawer-panel">
            {navItems.map((item) => {
              const Icon = item.icon;
              return (
                <NavLink
                  key={item.to}
                  to={item.to}
                  end={item.end}
                  onClick={() => setDrawerOpen(false)}
                  className={({ isActive }) => `mobile-drawer-link${isActive ? ' active' : ''}`}
                >
                  <Icon size={19} />
                  <span>{item.label}</span>
                </NavLink>
              );
            })}

            <hr style={{ border: 'none', borderTop: '1px solid var(--color-border)', margin: '8px 0' }} />

            {user ? (
              <>
                <Link to="/profile" className="mobile-drawer-link" onClick={() => setDrawerOpen(false)}>
                  <User size={19} />
                  <span>{t('navProfile')} ({user.name})</span>
                </Link>
                <button
                  type="button"
                  className="mobile-drawer-link"
                  style={{ border: 'none', background: 'transparent', cursor: 'pointer', textAlign: 'left', color: 'var(--color-danger)' }}
                  onClick={() => {
                    logout();
                    setDrawerOpen(false);
                  }}
                >
                  <LogOut size={19} />
                  <span>{t('navLogout')}</span>
                </button>
              </>
            ) : (
              <Link to="/auth" className="btn btn-primary btn-block" onClick={() => setDrawerOpen(false)}>
                {t('navLogin')}
              </Link>
            )}
          </div>
        </div>
      )}
    </>
  );
}
