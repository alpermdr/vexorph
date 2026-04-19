import React from 'react';
import styles from './StatusChip.module.css';

/**
 * status: 'online' | 'offline' | 'loading' | 'cache' | 'error'
 */
export default function StatusChip({ label, status = 'online' }) {
  return (
    <div className={`${styles.chip} ${styles[status]}`}>
      <span className={styles.dot} />
      <span className={styles.label}>{label}</span>
    </div>
  );
}
