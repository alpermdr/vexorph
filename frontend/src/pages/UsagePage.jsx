import React, { useState, useEffect } from 'react';
import { useAuth } from '../context/AuthContext';
import api from '../api/client';
import TokenUsageBar from '../components/ui/TokenUsageBar';
import styles from './UsagePage.module.css';

export default function UsagePage() {
  const { userKey } = useAuth();
  const [usageData, setUsageData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    const fetchUsage = async () => {
      try {
        const res = await api.post('/api/usage', { key: userKey });
        setUsageData(res.data);
      } catch (err) {
        setError('Failed to fetch token usage data. Is the backend running?');
        console.error(err);
      } finally {
        setLoading(false);
      }
    };

    fetchUsage();
  }, [userKey]);

  return (
    <div className={styles.root}>
      <header className={styles.header}>
        <h1 className={styles.title}>Usage Analytics</h1>
        <p className={styles.subtitle}>Real-time token consumption across the Vexorph orchestrator.</p>
      </header>

      <div className={styles.content}>
        {loading ? (
          <div className={styles.loading}>
            <span className="material-symbols-outlined anim-spin">refresh</span>
            <p>Syncing telemetry...</p>
          </div>
        ) : error ? (
          <div className={styles.error}>{error}</div>
        ) : usageData && (
          <>
            <div className={styles.overviewCard}>
              <div className={styles.cardHeader}>
                <span className="material-symbols-outlined">data_usage</span>
                <h2>Global Token Budget</h2>
              </div>
              
              <TokenUsageBar 
                used={usageData.token_count} 
                limit={usageData.max_budget} 
                tier={usageData.tier || 'Enterprise'} 
              />
              
              <div className={styles.statsGrid}>
                <div className={styles.statBox}>
                  <span>Total Queries</span>
                  <strong>{Math.floor(usageData.token_count / 250).toLocaleString()}</strong>
                </div>
                <div className={styles.statBox}>
                  <span>Est. Cost</span>
                  <strong>${(usageData.token_count / 1000 * 0.0015).toFixed(2)}</strong>
                </div>
                <div className={styles.statBox}>
                  <span>Cache Hits</span>
                  <strong>~14.2%</strong>
                </div>
              </div>
            </div>

            <div className={styles.chartsGrid}>
              <div className={styles.chartCard}>
                <h3>Usage by Provider</h3>
                <div className={styles.barWrap}>
                  <div className={styles.barLabel}>OpenAI (gpt-4o)</div>
                  <div className={styles.barTrack}><div className={styles.barFill} style={{width: '65%', background: '#fff'}}/></div>
                </div>
                <div className={styles.barWrap}>
                  <div className={styles.barLabel}>Anthropic (claude-3.5)</div>
                  <div className={styles.barTrack}><div className={styles.barFill} style={{width: '25%', background: '#c8c6c5'}}/></div>
                </div>
                <div className={styles.barWrap}>
                  <div className={styles.barLabel}>Google (gemini-1.5)</div>
                  <div className={styles.barTrack}><div className={styles.barFill} style={{width: '10%', background: '#919191'}}/></div>
                </div>
              </div>

              <div className={styles.chartCard}>
                <h3>Routing Logic Efficiency</h3>
                <div className={styles.barWrap}>
                  <div className={styles.barLabel}>Cost Optimized (Saved ~$12.40)</div>
                  <div className={styles.barTrack}><div className={styles.barFill} style={{width: '80%', background: 'var(--color-success)'}}/></div>
                </div>
                <div className={styles.barWrap}>
                  <div className={styles.barLabel}>Speed Optimized</div>
                  <div className={styles.barTrack}><div className={styles.barFill} style={{width: '15%', background: 'var(--color-primary)'}}/></div>
                </div>
                <div className={styles.barWrap}>
                  <div className={styles.barLabel}>Accuracy Optimized</div>
                  <div className={styles.barTrack}><div className={styles.barFill} style={{width: '5%', background: 'var(--color-warning)'}}/></div>
                </div>
              </div>
            </div>
          </>
        )}
      </div>
    </div>
  );
}
