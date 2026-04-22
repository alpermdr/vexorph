import React from 'react';
import { NavLink, useNavigate } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import logoIcon from '../../assets/logo_icon.png';
import logoIconBlack from '../../assets/logo_icon_black.png';
import styles from './Sidebar.module.css';

const NAV = [
  { to: '/dashboard/chat',    icon: 'chat',            label: 'Chat' },
  { to: '/dashboard/cluster', icon: 'hub',             label: 'VexaCluster' },
  { to: '/dashboard/usage',   icon: 'bar_chart',       label: 'Usage' },
  { to: '/dashboard/team',    icon: 'groups',          label: 'Team' },
  { to: '/dashboard/purchase',icon: 'shopping_cart',    label: 'Purchase' },
  { to: '/dashboard/settings',icon: 'tune',            label: 'Settings' },
];

export default function Sidebar() {
  const { userKey, logout } = useAuth();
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
          src={logoIcon} 
          alt="VEXORPH Logo" 
          style={{ height: 24 }} 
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
        <div style={{ marginBottom: '12px' }}>
          <button 
            onClick={() => navigate('/kvkk')} 
            className={styles.logout} 
            style={{ fontSize: '11px', opacity: 0.6, background: 'none', border: 'none', width: 'auto', padding: 0 }}
          >
            KVKK Aydınlatma
          </button>
        </div>
          <button className={styles.logout} onClick={handleLogout} style={{ flex: 1 }}>
            <span className="material-symbols-outlined">logout</span>
            <span>Logout</span>
          </button>
      </div>
    </aside>
  );
}
