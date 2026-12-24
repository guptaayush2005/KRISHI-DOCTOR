import { NavLink } from 'react-router-dom';
import { Home, ScanLine, MessageSquare, LayoutDashboard, User } from 'lucide-react';
import { useLanguage } from '../context/LanguageContext';
import { useAuth } from '../context/AuthContext';

export default function BottomNav() {
  const { t } = useLanguage();
  const { user } = useAuth();

  return (
    <nav className="bottom-nav" aria-label="Mobile quick navigation">
      <NavLink to="/" end className={({ isActive }) => `bottom-nav-item${isActive ? ' active' : ''}`}>
        <Home size={20} />
        <span>{t('navHome')}</span>
      </NavLink>

      <NavLink to="/assistant" className={({ isActive }) => `bottom-nav-item${isActive ? ' active' : ''}`}>
        <MessageSquare size={20} />
        <span>{t('navAssistant')}</span>
      </NavLink>

      <NavLink to="/scan" className="bottom-nav-item bottom-nav-scan" aria-label={t('navScan')}>
        <span className="bottom-nav-scan-btn">
          <ScanLine size={24} />
        </span>
      </NavLink>

      <NavLink to="/dashboard" className={({ isActive }) => `bottom-nav-item${isActive ? ' active' : ''}`}>
        <LayoutDashboard size={20} />
        <span>{t('navDashboard')}</span>
      </NavLink>

      <NavLink
        to={user ? '/profile' : '/auth'}
        className={({ isActive }) => `bottom-nav-item${isActive ? ' active' : ''}`}
      >
        <User size={20} />
        <span>{user ? t('navProfile') : t('navLogin')}</span>
      </NavLink>
    </nav>
  );
}
