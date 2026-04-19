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
      // Backend uses { key } for authentication
      const res = await api.post('/api/login', { key });
      
      if (res.data.success) {
        login(key); // Save to context & localStorage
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
      <div className={styles.container}>
        <div className={styles.logoWrap}>
          <img src={theme === 'dark' ? logoIconBlack : logoIcon} alt="VEXORPH Logo" style={{ width: 48, height: 48 }} />
        </div>
        
        <h1 className={styles.title}>VEXORPH</h1>
        <p className={styles.subtitle}>Enter your system key to authenticate.</p>

        <form onSubmit={handleLogin} className={styles.form}>
          <Input
            label="System Key"
            type="password"
            icon="key"
            placeholder="••••••••••••"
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
          <p>Don't have a system key? Contact your cluster administrator.</p>
          <a href="/">← Return to Base</a>
        </div>
      </div>
    </div>
  );
}
