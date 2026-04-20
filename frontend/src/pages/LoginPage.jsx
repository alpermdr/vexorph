import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { useTheme } from '../context/ThemeContext';
import api from '../api/client';
import Input from '../components/ui/Input';
import Button from '../components/ui/Button';
import logoIcon from '../assets/logo_icon.png';
import logoIconBlack from '../assets/logo_icon_black.png';
import styles from './LoginPage.module.css';

export default function LoginPage() {
  const [key, setKey] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const { login } = useAuth();
  const { theme } = useTheme();
  const navigate = useNavigate();

  const handleLogin = async (e) => {
    e.preventDefault();
    if (!key.trim()) {
      setError('System key is required');
      return;
    }

    setLoading(true);
    setError('');

    try {
      const res = await api.post('/api/login', { key });
      
      if (res.data.success) {
        login(key); 
        navigate('/dashboard/chat');
      } else {
        setError(res.data.detail || 'Invalid system key');
      }
    } catch (err) {
      if (err.response?.status === 401 || err.response?.status === 403) {
        setError('Invalid system key. Access denied.');
      } else {
        setError('Network error. Vexorph node unreachable.');
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className={styles.root}>
      {/* ── Left Panel (SaaS Branding) ── */}
      <div className={styles.leftPanel}>
        <div className={styles.leftBgGraphic}></div>
        <div className={styles.leftContent}>
          <h2>Accelerate Your AI Infrastructure</h2>
          <p>
            Join thousands of enterprise teams managing complex AI workloads with sub-second failover, strategic routing, and zero wasted capital.
          </p>
          <div className={styles.statGrid}>
            <div className={styles.statItem}>
              <span className={styles.statValue}>1.4M+</span>
              <span className={styles.statLabel}>Active Enterprise Users</span>
            </div>
            <div className={styles.statItem}>
              <span className={styles.statValue}>8.2B+</span>
              <span className={styles.statLabel}>Daily Tasks Processed</span>
            </div>
          </div>
        </div>
      </div>

      {/* ── Right Panel (Auth Form) ── */}
      <div className={styles.rightPanel}>
        <div className={styles.container}>
          <div className={styles.logoWrap}>
            <img 
              src={theme === 'dark' ? logoIcon : logoIconBlack} 
              alt="VEXORPH Logo" 
              style={{ width: 40, height: 40, cursor: 'pointer' }} 
              onClick={() => navigate('/')}
            />
          </div>
          
          <h1 className={styles.title}>Welcome back</h1>
          <p className={styles.subtitle}>Enter your system key to access the dashboard.</p>

          <div className={styles.ssoContainer}>
            <button className={styles.ssoBtn} type="button" disabled title="SSO requires System Key">
              <img src="https://authjs.dev/img/providers/github.svg" alt="GitHub" width={18} style={{ filter: theme === 'dark' ? 'invert(1)' : 'none' }} />
              GitHub
            </button>
            <button className={styles.ssoBtn} type="button" disabled title="SSO requires System Key">
              <img src="https://authjs.dev/img/providers/google.svg" alt="Google" width={18} />
              Google
            </button>
          </div>

          <div className={styles.divider}>or</div>

          <form onSubmit={handleLogin} className={styles.form}>
            <Input
              label="System Key"
              type="password"
              icon="key"
              placeholder="vX-..."
              value={key}
              onChange={(e) => setKey(e.target.value)}
              error={error}
              autoFocus
            />

            <Button type="submit" fullWidth loading={loading} size="lg" className={styles.submitBtn}>
              Authenticate
            </Button>
          </form>

          <div className={styles.footer}>
            <p>Don't have a system key? <a href="#">Contact Admin</a></p>
          </div>
        </div>
      </div>
    </div>
  );
}
