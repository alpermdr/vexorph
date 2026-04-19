import React, { useEffect, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import styles from './LandingPage.module.css';

const FEATURES = [
  { icon: 'route',                title: 'Smart Routing',        desc: 'Routes every query to the most efficient model in milliseconds based on complexity and cost.' },
  { icon: 'bolt',                 title: 'Fast Response',        desc: 'Ultra-low overhead averaging 12ms. Global failover ensures 99.99% uptime.' },
  { icon: 'shield',               title: 'Uninterrupted Access', desc: 'Automatic provider failover — if one goes down, another takes over instantly.' },
  { icon: 'account_balance_wallet',title: 'Cost Controller',    desc: 'Set daily/monthly token budgets. Vexorph auto-switches to economy models when limits approach.' },
  { icon: 'hub',                  title: 'Multi-Provider',       desc: 'OpenAI, Anthropic, Google, Meta — all managed through a single unified API key.' },
];

const STATS = [
  { value: '4.2B+',  label: 'Processed Tokens' },
  { value: '99.99%', label: 'Uptime SLA' },
  { value: '12ms',   label: 'Avg. Latency' },
  { value: '120+',   label: 'LLM Models' },
];

const PRICING = [
  {
    tier: 'Starter',
    price: 'Free',
    highlight: false,
    badge: null,
    features: ['500k tokens / month', 'Standard Routing', 'Single User', 'Community Support'],
  },
  {
    tier: 'Professional',
    price: '$49',
    period: '/mo',
    highlight: true,
    badge: 'MOST POPULAR',
    features: ['Unlimited Requests', 'Advanced Cost Analytics', 'Priority Support 24/7', 'Custom Metadata Routing', 'Semantic Cache'],
  },
  {
    tier: 'Enterprise',
    price: 'Custom',
    highlight: false,
    badge: null,
    features: ['Custom SLA', 'On-premise Deployment', 'Dedicated Account Manager', 'SSO & RBAC', 'Volume Discounts'],
  },
];

export default function LandingPage() {
  const navigate = useNavigate();
  const heroRef = useRef(null);

  // Parallax dot-grid on mouse move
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
            <span className="material-symbols-outlined" style={{ fontVariationSettings: "'FILL' 1" }}>token</span>
            VEXORPH
          </div>
          <div className={styles.navLinks}>
            <a href="#features">Technology</a>
            <a href="#pricing">Pricing</a>
            <a href="#stats">Stats</a>
          </div>
          <button className={styles.loginBtn} onClick={() => navigate('/login')}>
            LOGIN
          </button>
        </div>
      </nav>

      {/* ── Hero ── */}
      <section className={styles.hero} ref={heroRef}>
        {/* Ambient glows */}
        <div className={styles.glow1} />
        <div className={styles.glow2} />
        <div className={styles.dotGrid} />

        <div className={styles.heroBadge}>
          <span className={styles.dot} />
          <span>v2.0 Monolith Engine — System Online</span>
        </div>

        <h1 className={styles.heroTitle}>
          Intelligent<br />
          <span className={styles.dimText}>LLM Orchestration</span>
        </h1>

        <p className={styles.heroSub}>
          Save <strong>60% on AI costs</strong> with smart routing across all major providers.{' '}
          One API. Infinite intelligence.
        </p>

        <div className={styles.heroCtas}>
          <button className={styles.ctaPrimary} onClick={() => navigate('/login')}>
            Get Started Free
          </button>
          <a href="#pricing" className={styles.ctaSecondary}>View Pricing</a>
        </div>

        {/* Live terminal widget */}
        <div className={styles.terminal}>
          <div className={styles.termDots}>
            <span style={{ background: '#ff5f57' }} />
            <span style={{ background: '#febc2e' }} />
            <span style={{ background: '#28c840' }} />
          </div>
          <pre className={styles.termCode}>{`POST /process   →  gemini/gemini-2.5-flash   2.4ms
routing_logic:  "cost_optimized"
selected:       "Vexorph-Compute-Alpha"
efficiency:     ↑ 64.2%  |  cost: ↓ -$0.0003`}</pre>
        </div>
      </section>

      {/* ── Stats ── */}
      <section className={styles.statsBar} id="stats">
        {STATS.map(({ value, label }) => (
          <div key={label} className={styles.statItem}>
            <div className={styles.statValue}>{value}</div>
            <div className={styles.statLabel}>{label}</div>
          </div>
        ))}
      </section>

      {/* ── Features ── */}
      <section className={styles.features} id="features">
        <div className={styles.sectionHeader}>
          <h2>Engineering-Grade<br /><span className={styles.dimText}>Orchestration Tools</span></h2>
          <div className={styles.rule} />
        </div>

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

      {/* ── Pricing ── */}
      <section className={styles.pricing} id="pricing">
        <div className={styles.sectionHeader} style={{ textAlign: 'center' }}>
          <h2>Flexible Scaling</h2>
          <p className={styles.sectionSub}>Designed for every scale of operation.</p>
        </div>

        <div className={styles.pricingGrid}>
          {PRICING.map(({ tier, price, period, highlight, badge, features }) => (
            <div
              key={tier}
              className={`${styles.pricingCard} ${highlight ? styles.pricingHighlight : ''}`}
            >
              {badge && <div className={styles.pricingBadge}>{badge}</div>}
              <div className={styles.pricingTier}>{tier}</div>
              <div className={styles.pricingPrice}>
                {price}<span className={styles.pricingPeriod}>{period}</span>
              </div>
              <ul className={styles.pricingFeatures}>
                {features.map((f) => (
                  <li key={f}>
                    <span className="material-symbols-outlined" style={{ fontSize: 16 }}>check</span>
                    {f}
                  </li>
                ))}
              </ul>
              <button
                className={highlight ? styles.ctaPrimary : styles.ctaOutline}
                onClick={() => navigate('/login')}
              >
                {highlight ? 'Get Started' : tier === 'Enterprise' ? 'Contact Sales' : 'Start Free'}
              </button>
            </div>
          ))}
        </div>
      </section>

      {/* ── Final CTA ── */}
      <section className={styles.finalCta}>
        <h2>Ready to Orchestrate<br />the Monolith?</h2>
        <button className={styles.ctaPrimary} onClick={() => navigate('/login')}>
          Start Now — It's Free
        </button>
        <p className={styles.ctaNote}>No credit card required. 14-day free trial.</p>
      </section>

      {/* ── Footer ── */}
      <footer className={styles.footer}>
        <div className={styles.footerBrand}>
          <span className="material-symbols-outlined" style={{ fontVariationSettings: "'FILL' 1" }}>token</span>
          <span>VEXORPH</span>
        </div>
        <p className={styles.footerCopy}>© 2024 VEXORPH. Orchestrating the future of intelligence.</p>
        <div className={styles.footerLinks}>
          {['Privacy Policy', 'Terms', 'Security', 'Status', 'GitHub'].map((l) => (
            <a key={l} href="#">{l}</a>
          ))}
        </div>
      </footer>
    </div>
  );
}
