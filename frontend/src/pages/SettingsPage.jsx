import React, { useState } from 'react';
import { useAuth } from '../context/AuthContext';
import Button from '../components/ui/Button';
import Input from '../components/ui/Input';
import styles from './SettingsPage.module.css';

export default function SettingsPage() {
  const { userKey } = useAuth();
  const [showKey, setShowKey] = useState(false);
  const [successMsg, setSuccessMsg] = useState('');
  
  // Fake state for demoing the "Generate New Key" flow matching the mockup
  const [generatedKey, setGeneratedKey] = useState('');

  const handleCopy = (text) => {
    navigator.clipboard.writeText(text);
    setSuccessMsg('Copied to clipboard');
    setTimeout(() => setSuccessMsg(''), 3000);
  };

  const handleGenerateKey = () => {
    // In reality this would call the backend. For the UI demo:
    setGeneratedKey('vx_' + Math.random().toString(36).substr(2, 24));
    setSuccessMsg('New System Key generated successfully.');
    setTimeout(() => setSuccessMsg(''), 5000);
  };

  return (
    <div className={styles.root}>
      <header className={styles.header}>
        <h1 className={styles.title}>System Settings</h1>
        <p className={styles.subtitle}>Manage your orchestration keys and node configuration.</p>
      </header>

      <div className={styles.content}>
        
        {/* Success Alert Banner (Matches api_key_basar_mesaj design) */}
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
              This key grants full access to the Vexorph orchestrator API and all underlying provider nodes. Keep it secure.
            </p>
            
            <div className={styles.keyDisplayWrap}>
              <div className={styles.keyInputWrap}>
                <input 
                  type={showKey ? 'text' : 'password'}
                  value={generatedKey || userKey}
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
                onClick={() => handleCopy(generatedKey || userKey)}
              >
                Copy
              </Button>
            </div>

            <div className={styles.dangerZone}>
              <div className={styles.dangerText}>
                <strong>Rotate System Key</strong>
                <p>Generating a new key will immediately invalidate your current key. Any active API integrations will fail until updated.</p>
              </div>
              <Button variant="danger" onClick={handleGenerateKey}>
                Generate New Key
              </Button>
            </div>
          </div>
        </div>

        <div className={styles.section}>
          <div className={styles.sectionHeader}>
            <span className="material-symbols-outlined">tune</span>
            <h2>Global Node Preferences</h2>
          </div>
          <div className={styles.card}>
            <div className={styles.preferenceRow}>
              <div className={styles.prefInfo}>
                <strong>Semantic Caching</strong>
                <p>Cache exact and semantically similar queries to reduce latency and cost.</p>
              </div>
              <label className={styles.switch}>
                <input type="checkbox" defaultChecked />
                <span className={styles.slider}></span>
              </label>
            </div>
            
            <div className={styles.preferenceRow}>
              <div className={styles.prefInfo}>
                <strong>Strict Cost Ceilings</strong>
                <p>Automatically block requests that exceed your maximum projected cost limits.</p>
              </div>
              <label className={styles.switch}>
                <input type="checkbox" />
                <span className={styles.slider}></span>
              </label>
            </div>
          </div>
        </div>

      </div>
    </div>
  );
}
