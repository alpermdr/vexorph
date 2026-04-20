import React from 'react';
import { NavLink, useNavigate } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import { useTheme } from '../../context/ThemeContext';
import logoIcon from '../../assets/logo_icon.png';
import logoIconBlack from '../../assets/logo_icon_black.png';
import styles from './Sidebar.module.css';

const NAV = [
  { to: '/dashboard/chat',    icon: 'chat',            label: 'Chat' },
  { to: '/dashboard/cluster', icon: 'hub',             label: 'VexaCluster' },
  { to: '/dashboard/team',    icon: 'groups',          label: 'Team' },
  { to: '/dashboard/purchase',icon: 'shopping_cart',    label: 'Purchase' },
  { to: '/dashboard/settings',icon: 'tune',            label: 'Settings' },
];

export default function Sidebar() {
  const { userKey, logout } = useAuth();
  const { theme, toggleTheme } = useTheme();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  return (
    <aside className={styles.sidebar}>
      {/* Logo */}
      <div className={styles.logo}>
        <img 
          src={theme === 'dark' ? logoIcon : logoIconBlack} 
          alt="VEXORPH Logo" 
          style={{ height: 24, mixBlendMode: theme === 'dark' ? 'screen' : 'multiply' }} 
        />
        <span className={styles.logoText}>VEXORPH</span>
      </div>

      {/* Nav Links */}
      <nav className={styles.nav}>
        {NAV.map(({ to, icon, label }) => (
          <NavLink
            key={to}
            to={to}
            className={({ isActive }) =>
              `${styles.navItem} ${isActive ? styles.active : ''}`
            }
          >
            <span className="material-symbols-outlined">{icon}</span>
            <span className={styles.navLabel}>{label}</span>
          </NavLink>
        ))}
      </nav>

      {/* Bottom section */}
      <div className={styles.bottom}>
        <div className={styles.userInfo}>
          <span className="material-symbols-outlined" style={{ fontSize: 16, color: 'var(--color-outline)' }}>
            key
          </span>
          <span className={styles.userKey}>{userKey}</span>
        </div>
        <div style={{ display: 'flex', gap: '8px' }}>
          <button className={styles.logout} onClick={toggleTheme} style={{ flex: 1 }}>
            <span className="material-symbols-outlined">{theme === 'light' ? 'dark_mode' : 'light_mode'}</span>
            <span>Theme</span>
          </button>
          <button className={styles.logout} onClick={handleLogout} style={{ flex: 1 }}>
            <span className="material-symbols-outlined">logout</span>
            <span>Logout</span>
          </button>
        </div>
      </div>
    </aside>
  );
}
