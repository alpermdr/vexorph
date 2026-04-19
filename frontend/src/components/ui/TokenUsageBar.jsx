import React from 'react';
import styles from './TokenUsageBar.module.css';

const TIER_COLORS = {
  Starter: '#919191',
  Plus:    '#c8c6c5',
  Pro:     '#ffffff',
};

export default function TokenUsageBar({ used = 0, limit = 500000, tier = 'Starter', percent = 0 }) {
  const pct = Math.min(percent || (limit > 0 ? (used / limit) * 100 : 0), 100);
  const danger = pct >= 90;
  const warning = pct >= 70;

  const color = danger ? 'var(--color-error)' : warning ? 'var(--color-warning)' : TIER_COLORS[tier] || '#fff';

  return (
    <div className={styles.root}>
      <div className={styles.header}>
        <span className={styles.tier} style={{ color }}>{tier}</span>
        <span className={styles.numbers}>
          <span className={styles.used}>{(used / 1000).toFixed(1)}k</span>
          <span className={styles.sep}>/</span>
          <span className={styles.limit}>{(limit / 1000000).toFixed(1)}M tokens</span>
        </span>
      </div>
      <div className={styles.track}>
        <div
          className={styles.fill}
          style={{ width: `${pct}%`, background: color }}
        />
      </div>
      <div className={styles.footer}>
        <span style={{ color: 'var(--color-outline)' }}>{pct.toFixed(1)}% used</span>
        <span style={{ color: 'var(--color-on-surface-muted)' }}>
          {((limit - used) / 1000).toFixed(0)}k remaining
        </span>
      </div>
    </div>
  );
}
