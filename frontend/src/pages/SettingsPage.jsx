import React, { useState } from 'react';
import { useAuth } from '../context/AuthContext';
import Button from '../components/ui/Button';
import styles from './SettingsPage.module.css';

export default function SettingsPage() {
  const { userKey } = useAuth();
  const [showKey, setShowKey] = useState(false);
  const [successMsg, setSuccessMsg] = useState('');

  const handleCopy = (text) => {
    navigator.clipboard.writeText(text);
    setSuccessMsg('Copied to clipboard');
    setTimeout(() => setSuccessMsg(''), 3000);
  };

  return (
    <div className={styles.root}>
      <header className={styles.header}>
        <h1 className={styles.title}>System Settings</h1>
        <p className={styles.subtitle}>Manage your orchestration keys and node configuration.</p>
      </header>

      <div className={styles.content}>
        
        {/* Success Alert Banner */}
        {successMsg && (
          <div className={`${styles.alert} ${styles.alertSuccess}`}>
            <span className="material-symbols-outlined">check_circle</span>
            <div className={styles.alertContent}>
              <strong>Operation Successful</strong>
              <p>{successMsg}</p>
            </div>
            <button className={styles.closeAlert} onClick={() => setSuccessMsg('')}>
              <span className="material-symbols-outlined">close</span>
            </button>
          </div>
        )}

        <div className={styles.section}>
          <div className={styles.sectionHeader}>
            <span className="material-symbols-outlined">key</span>
            <h2>Active System Key</h2>
          </div>
          
          <div className={styles.card}>
            <p className={styles.cardDesc}>
              This key grants full access to the Vexorph orchestrator and all underlying provider nodes. Keep it secure.
            </p>
            
            <div className={styles.keyDisplayWrap}>
              <div className={styles.keyInputWrap}>
                <input 
                  type={showKey ? 'text' : 'password'}
                  value={userKey}
                  readOnly
                  className={styles.keyInput}
                />
                <button 
                  type="button" 
                  className={styles.iconBtn} 
                  onClick={() => setShowKey(!showKey)}
                  title={showKey ? 'Hide key' : 'Show key'}
                >
                  <span className="material-symbols-outlined">
                    {showKey ? 'visibility_off' : 'visibility'}
                  </span>
                </button>
              </div>
              <Button 
                variant="secondary" 
                icon="content_copy"
                onClick={() => handleCopy(userKey)}
              >
                Copy
              </Button>
            </div>
          </div>
        </div>

      </div>
    </div>
  );
}
