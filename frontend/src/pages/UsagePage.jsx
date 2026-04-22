import React, { useState, useEffect } from 'react';
import { useAuth } from '../context/AuthContext';
import api from '../api/client';
import styles from './UsagePage.module.css';

export default function UsagePage() {
  const { userKey } = useAuth();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchUsage = async () => {
      try {
        setLoading(true);
        const res = await api.post('/api/usage', {});
        setData(res.data);
      } catch (err) {
        console.error('Failed to fetch usage:', err);
        setError('Failed to load usage data. Please try again later.');
      } finally {
        setLoading(false);
      }
    };

    if (userKey) {
      fetchUsage();
    }
  }, [userKey]);

  if (loading) {
    return (
      <div className={styles.root}>
        <div className={styles.header}>
          <div className={styles.title}>Loading statistics...</div>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className={styles.root}>
        <div className={styles.header}>
          <div className={styles.title} style={{ color: 'var(--color-error)' }}>Error</div>
          <p className={styles.subtitle}>{error}</p>
        </div>
      </div>
    );
  }

  const { tokens_used, tokens_limit, percent } = data || { tokens_used: 0, tokens_limit: 0, percent: 0 };

  const getIndicatorClass = () => {
    if (percent > 90) return styles.indicatorDanger;
    if (percent > 70) return styles.indicatorWarning;
    return styles.indicator;
  };

  const getStatusText = () => {
    if (percent > 90) return 'Critical Limit';
    if (percent > 70) return 'High Usage';
    return 'Healthy Status';
  };

  return (
    <div className={styles.root}>
      <header className={styles.header}>
        <h1 className={styles.title}>System Consumption</h1>
        <p className={styles.subtitle}>Real-time monitoring of your Vexorph token allocation.</p>
      </header>

      <div className={styles.grid}>
        {/* Main Consumption Card */}
        <div className={`${styles.card} ${styles.cardLarge}`}>
          <span className={styles.label}>Token Allocation</span>
          <div className={styles.percentage}>{percent}%</div>
          <div className={styles.value}>
            {tokens_used.toLocaleString()}
            <span style={{ fontSize: 20, color: 'var(--color-text-dim)', fontWeight: 500, marginLeft: 12 }}>
              / {tokens_limit.toLocaleString()}
            </span>
          </div>
          <div className={getIndicatorClass()}>
            <span className="material-symbols-outlined" style={{ fontSize: 14 }}>
              {percent > 90 ? 'error' : percent > 70 ? 'warning' : 'check_circle'}
            </span>
            {getStatusText()}
          </div>

          <div className={styles.progressContainer}>
            <div 
              className={styles.progressBar} 
              style={{ width: `${Math.min(percent, 100)}%` }}
            />
          </div>
        </div>

        {/* Info Card 1 */}
        <div className={styles.card}>
          <span className={styles.label}>Available Balance</span>
          <div className={styles.value} style={{ color: 'var(--color-primary)' }}>
            {(tokens_limit - tokens_used).toLocaleString()}
          </div>
          <div className={styles.subvalue}>Tokens remaining in your current tier</div>
        </div>

        {/* Info Card 2 */}
        <div className={styles.card}>
          <span className={styles.label}>Current Node</span>
          <div className={styles.value} style={{ fontSize: 24 }}>
            {data.username ? `vx-${data.username.substring(0, 8)}...` : 'N/A'}
          </div>
          <div className={styles.subvalue}>Active system authentication key</div>
        </div>
      </div>
    </div>
  );
}
