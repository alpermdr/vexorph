import React, { useEffect, useRef, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useTheme } from '../context/ThemeContext';
import api from '../api/client';
import logoIcon from '../assets/logo_icon.png';
import logoIconBlack from '../assets/logo_icon_black.png';
import styles from './LandingPage.module.css';

const FEATURES = [
  { icon: 'monitoring',          title: 'Deep Analytics',       desc: 'Comprehensive observability into every request. Track latency, costs, and token usage across your entire infrastructure in real-time.' },
  { icon: 'route',               title: 'Smart Routing',        desc: 'Routes every query to the most efficient model in milliseconds based on complexity and cost.' },
  { icon: 'account_balance_wallet',title: 'Cost Controller',    desc: 'Set strict daily token budgets. Vexorph automatically blocks over-limit requests to guarantee cost ceilings.' },
];

const MODELS = [
  'OpenAI GPT-4o', 'Anthropic Claude 3.5 Sonnet', 'Google Gemini 1.5 Pro', 'Meta Llama 3', 'Mistral Large', 'Cohere Command R+', 'xAI Grok'
];

export default function LandingPage() {
  const navigate = useNavigate();
  const heroRef = useRef(null);
  const { theme, toggleTheme } = useTheme();

  const [purchaseModalOpen, setPurchaseModalOpen] = useState(false);
  const [purchasedKey, setPurchasedKey] = useState('');
  const [purchaseLoading, setPurchaseLoading] = useState(false);
  const [purchaseError, setPurchaseError] = useState('');

  const handlePurchase = async () => {
    setPurchaseModalOpen(true);
    setPurchaseError('');

    const existingKey = localStorage.getItem('vexorph_system_key');
    if (existingKey) {
      setPurchasedKey(existingKey);
      return;
    }

    setPurchaseLoading(true);
    setPurchasedKey('');
    try {
      const res = await api.post('/api/purchase');
      if (res.data.success) {
        setPurchasedKey(res.data.key);
        localStorage.setItem('vexorph_system_key', res.data.key);
      } else {
        setPurchaseError('Failed to generate key.');
      }
    } catch (err) {
      setPurchaseError('Network error while generating key.');
    } finally {
      setPurchaseLoading(false);
    }
  };

  useEffect(() => {
    const handleMove = (e) => {
      if (!heroRef.current) return;
      const { clientX, clientY } = e;
      const cx = window.innerWidth / 2;
      const cy = window.innerHeight / 2;
      const dx = (clientX - cx) / cx;
      const dy = (clientY - cy) / cy;
      heroRef.current.style.backgroundPosition = `${50 + dx * 3}% ${50 + dy * 3}%`;
    };
    window.addEventListener('mousemove', handleMove);
    return () => window.removeEventListener('mousemove', handleMove);
  }, []);

  return (
    <div className={styles.root}>
      {/* ── Top Nav ── */}
      <nav className={styles.nav}>
        <div className={styles.navInner}>
          <div className={styles.brand}>
            <img src={theme === 'dark' ? logoIconBlack : logoIcon} alt="VEXORPH Logo" style={{ height: 24 }} />
            VEXORPH
          </div>
          <div className={styles.navLinks}>
            <a href="#analytics">Analytics</a>
            <a href="#orchestration">Orchestration</a>
            <a href="#features">Platform</a>
          </div>
          <div style={{ display: 'flex', gap: '16px', alignItems: 'center' }}>
            <button 
              onClick={toggleTheme} 
              style={{ background: 'transparent', border: 'none', color: 'var(--color-on-surface)', cursor: 'pointer', display: 'flex' }}
            >
              <span className="material-symbols-outlined">
                {theme === 'light' ? 'dark_mode' : 'light_mode'}
              </span>
            </button>
            <button className={styles.loginBtn} onClick={() => navigate('/login')}>
              LOGIN
            </button>
          </div>
        </div>
      </nav>

      {/* ── Hero ── */}
      <section className={styles.hero} ref={heroRef}>
        <div className={styles.glow1} />
        <div className={styles.glow2} />
        <div className={styles.dotGrid} />

        <div className={styles.heroContent}>
          <div className={styles.heroBadge}>
            <span className={styles.dot} />
            <span>v2.0 Orchestrator — Live Metrics Active</span>
          </div>

          <h1 className={styles.heroTitle}>
            Unify Your<br />
            <span className={styles.dimText}>AI Operations</span>
          </h1>

          <p className={styles.heroSub}>
            Deploy autonomous workflows with unparalleled observability. 
            Track <strong>costs, tokens, and latency</strong> across every major provider from a single dashboard.
          </p>

          <div className={styles.heroCtas}>
            <button className={styles.ctaPrimary} onClick={handlePurchase}>
              Purchase Key
            </button>
            <button className={styles.ctaSecondary} onClick={() => navigate('/login')}>
              View Dashboard
            </button>
          </div>
        </div>

        {/* Dashboard Analytics Mockup */}
        <div className={styles.heroVisual} id="analytics">
          <div className={styles.dashboardMockup}>
            <div className={styles.mockupHeader}>
              <div className={styles.mockupDot} style={{ background: '#ff5f57' }} />
              <div className={styles.mockupDot} style={{ background: '#febc2e' }} />
              <div className={styles.mockupDot} style={{ background: '#28c840' }} />
              <span style={{ marginLeft: '12px', fontSize: '11px', fontFamily: 'var(--font-mono)', color: 'var(--color-on-surface-muted)' }}>
                Vexorph Analytics // Live
              </span>
            </div>
            
            <div className={styles.mockupBody}>
              <div className={styles.mockupRow}>
                <div className={styles.mockupCard}>
                  <span className={styles.mockupLabel}>Total Cost Reduction</span>
                  <span className={`${styles.mockupValue} ${styles.positive}`}>-64.2%</span>
                </div>
                <div className={styles.mockupCard}>
                  <span className={styles.mockupLabel}>Tokens Processed</span>
                  <span className={styles.mockupValue}>4.2B+</span>
                </div>
              </div>
              <div className={styles.mockupCard}>
                <span className={styles.mockupLabel}>Latency & Throughput Over Time</span>
                <div className={styles.mockupChart} />
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* ── Marquee ── */}
      <section className={styles.marqueeSection}>
        <div className={styles.marqueeContent}>
          {[...MODELS, ...MODELS, ...MODELS].map((model, i) => (
            <div key={i} className={styles.marqueeItem}>
              <span className="material-symbols-outlined" style={{ fontSize: 18 }}>hub</span>
              {model}
            </div>
          ))}
        </div>
      </section>

      {/* ── Architecture Flow ── */}
      <section className={styles.flowSection} id="orchestration">
        <div className={styles.flowHeader}>
          <span className={styles.highlightText}>Intelligent Routing</span>
          <h2>Automated Model Selection</h2>
          <p className={styles.dimText}>Vexorph analyzes every query and routes it to the optimal provider based on your cost and latency preferences.</p>
        </div>
        
        <div className={styles.flowDiagram}>
          <div className={styles.flowNode}>
            <h3>Your App</h3>
            <span className={styles.highlightText}>API Request</span>
          </div>
          <div className={styles.flowArrow} />
          <div className={styles.flowNode} style={{ borderColor: 'var(--color-primary)' }}>
            <span className="material-symbols-outlined" style={{ fontSize: 32, color: 'var(--color-primary)', marginBottom: 12 }}>token</span>
            <h3>Vexorph Engine</h3>
            <span className={styles.dimText}>Cost & Context Analysis</span>
          </div>
          <div className={styles.flowArrow} />
          <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
            <div className={styles.flowNode} style={{ padding: '16px' }}>
              <span className={styles.highlightText}>Complex</span>
              <h4>GPT-4o</h4>
            </div>
            <div className={styles.flowNode} style={{ padding: '16px', background: 'var(--color-surface)' }}>
              <span className={styles.highlightText} style={{ color: 'var(--color-success)' }}>Standard</span>
              <h4>Claude 3.5 Haiku</h4>
            </div>
          </div>
        </div>
      </section>

      {/* ── Features ── */}
      <section className={styles.features} id="features">
        <div className={styles.bentoGrid}>
          {FEATURES.map(({ icon, title, desc }, i) => (
            <div
              key={title}
              className={`${styles.bentoCard} ${i === 0 ? styles.bentoWide : ''}`}
            >
              <span className="material-symbols-outlined" style={{ fontSize: 36, fontVariationSettings: "'FILL' 0" }}>
                {icon}
              </span>
              <h3>{title}</h3>
              <p>{desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* ── Purchase Modal ── */}
      {purchaseModalOpen && (
        <div className={styles.modalOverlay}>
          <div className={styles.modal}>
            <button className={styles.closeBtn} onClick={() => setPurchaseModalOpen(false)}>
              <span className="material-symbols-outlined">close</span>
            </button>
            
            <div className={styles.modalContent}>
              <span className="material-symbols-outlined" style={{ fontSize: 48, color: 'var(--color-primary)' }}>
                vpn_key
              </span>
              
              <h2 className={styles.modalTitle}>Your System Key</h2>
              
              {purchaseLoading ? (
                <p>Provisioning secure key...</p>
              ) : purchaseError ? (
                <div className={styles.errorBox}>{purchaseError}</div>
              ) : (
                <>
                  <p className={styles.dimText}>
                    This is your unique Vexorph system key. Keep it secure, it grants full access to the orchestration engine.
                  </p>
                  <div className={styles.keyBox}>{purchasedKey}</div>
                  <button className={styles.ctaPrimary} onClick={() => navigate('/login')} style={{ width: '100%' }}>
                    Proceed to Dashboard
                  </button>
                </>
              )}
            </div>
          </div>
        </div>
      )}

      {/* ── Footer ── */}
      <footer className={styles.footer}>
        <div className={styles.footerBrand}>
          <img src={theme === 'dark' ? logoIconBlack : logoIcon} alt="VEXORPH Logo" style={{ height: 20 }} />
          <span>VEXORPH</span>
        </div>
        <p className={styles.footerCopy}>© 2024 VEXORPH. Built for production scale orchestration.</p>
      </footer>
    </div>
  );
}
