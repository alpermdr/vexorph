import React, { useEffect, useRef, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useTheme } from '../context/ThemeContext';
import api from '../api/client';
import logoIcon from '../assets/logo_icon.png';
import logoIconBlack from '../assets/logo_icon_black.png';
import styles from './LandingPage.module.css';

const TRANSLATIONS = {
  en: {
    nav: { orchestration: 'Orchestration', platform: 'Platform', login: 'LOGIN' },
    hero: {
      title: ['Smart LLM', 'Orchestration'],
      sub: 'Reduce LLM costs by up to 89.1% using Predictive Routing and Semantic Caching. Achieve 100% failover resilience across OpenAI, Anthropic, and Google.',
      ctaPrimary: 'Purchase Key',
      ctaSecondary: 'View Dashboard'
    },
    mockup: {
      worldwide: 'GLOBAL AI MARKET',
      users: 'Active Enterprise Users',
      tasks: 'Daily AI Queries',
      chart: 'World LLM Growth by Year'
    },
    about: {
      highlight: 'The Strategic Software',
      title: 'What is Vexorph?',
      text: 'Vexorph is an enterprise-grade, user-assisted AI platform that acts as an intelligent orchestrator between you and global AI providers like OpenAI, Anthropic, and Google. Unlike traditional agent frameworks that focus solely on multi-turn logic, Vexorph focuses entirely on ROI and resilience. It intercepts every query, analyzes its complexity in real-time, and routes it to the most cost-effective model that can successfully complete the task—all while maintaining a 100% failover guarantee and sub-second caching.'
    },
    userSection: {
      badge: 'USER-READY SOFTWARE',
      title: 'Built for People, Not Just Machines',
      desc: "Vexorph isn't just a backend tool or an API layer. It is a powerful, user-centric software platform designed for direct interaction. With our intuitive dashboard, anyone—from business analysts to developers—can manage complex AI workflows, monitor cost savings, and optimize performance without writing code.",
      quote: "Vexorph is more than just infrastructure for developers; it is a powerful software solution built for end-users to directly interact with and orchestrate their AI workflows.",
      features: [
        { title: 'Accessible Power', desc: 'Sophisticated orchestration made simple through a premium user interface.' },
        { title: 'Team Collaboration', desc: 'Invite your entire team to manage and monitor AI assets in one central hub.' },
        { title: 'Secure Execution', desc: 'Enterprise-grade security protocols for all your AI interactions.' }
      ]
    },
    routing: {
      highlight: 'Just-Enough Intelligence',
      title: 'Predictive Routing Engine',
      desc: 'Vexorph analyzes task complexity before execution, routing simple queries to fast Lite models ($0.03) and complex logic to Strategic models ($15.00), preventing accidental overspending.',
      analysis: 'Cost & Context Analysis',
      strategic: 'Strategic Task',
      simple: 'Simple Task'
    },
    features: {
      title: 'The Strategic Middleware',
      items: [
        { title: 'Semantic Caching', desc: 'Vexorph’s advanced caching layer identifies synonymous and highly similar queries, serving them instantly from the local cache. This bypasses the LLM provider entirely, achieving a proven 24.3% hit rate.' },
        { title: 'Predictive Routing', desc: 'Never waste expensive AI model credits on simple requests again. Vexorph enforces a strict "Just-Enough Intelligence" principle, analyzing query complexity before execution.' },
        { title: 'Zero Downtime Failover', desc: 'Built for enterprise resilience, Vexorph guarantees high availability. If your primary provider experiences an outage, our engine triggers a seamless 0.4-second failover.' },
        { title: 'Multi-Path Execution', desc: 'The Multi-Path Dynamic Execution (MPDE) engine breaks down massive workloads into parallel streams, reducing processing time from hours to seconds.' }
      ]
    },
    roi: {
      title: 'The Cost of Inefficiency',
      desc: 'Directly integrating expensive models for every task wastes massive amounts of capital. Here is the cost for processing 1,000,000 tokens of mixed-complexity tasks.',
      without: 'Without Vexorph',
      with: 'With Vexorph',
      pure: 'Pure GPT-4o',
      hybrid: 'Hybrid Caching'
    },
    comparison: {
      title: 'Why Vexorph?',
      sub: 'While Agent frameworks focus on what to build, Vexorph focuses on how to do it fastest and cheapest.',
      agents: {
        title: 'Agent Frameworks (CrewAI / MassGen)',
        items: ['High Token Cost (Multi-turn Logic)', 'High Latency (>5s per task)', 'Usually locked to specific models']
      },
      vexorph: {
        title: 'Vexorph Platform',
        items: ['Minimal Cost (Lite Model Focus)', 'Lightning Fast (<1s via Cache & Routing)', '100% Provider Agnostic Failover']
      }
    },
    footer: {
      copy: '© 2024 VEXORPH. Built for production scale orchestration.'
    }
  },
  tr: {
    nav: { orchestration: 'Orkestrasyon', platform: 'Platform', login: 'GİRİŞ' },
    hero: {
      title: ['Akıllı LLM', 'Orkestrasyonu'],
      sub: 'Akıllı yönlendirme ve gelişmiş önbellekleme teknolojisiyle yapay zeka maliyetlerinizi %89.1 oranında azaltın. Kesintisiz altyapı desteğiyle projelerinizi güvence altına alın.',
      ctaPrimary: 'Anahtar Satın Al',
      ctaSecondary: 'Panel\'i Görüntüle'
    },
    mockup: {
      worldwide: 'KÜRESEL AI PAZARI',
      users: 'Aktif Kurumsal Kullanıcılar',
      tasks: 'Günlük AI Sorguları',
      chart: 'Yıllara Göre Dünya LLM Büyümesi'
    },
    about: {
      highlight: 'Stratejik Yazılım',
      title: 'Vexorph Nedir?',
      text: 'Vexorph; OpenAI, Anthropic ve Google gibi dev servisleri tek bir merkezden yönetmenizi sağlayan akıllı bir kontrol merkezidir. Karmaşık sistemlerin aksine, Vexorph tamamen maliyet tasarrufu ve kesintisiz çalışmaya odaklanır. Gelen her soruyu anında analiz eder, en kaliteli sonucu en ucuza verecek modele yönlendirir. Böylece hem paradan tasarruf eder hem de sistemin asla kapanmamasını sağlarsınız.'
    },
    userSection: {
      badge: 'KULLANICI DOSTU YAZILIM',
      title: 'Sadece Makineler İçin Değil, İnsanlar İçin Geliştirildi',
      desc: "Vexorph sadece teknik bir araç değil, herkesin kullanabileceği kapsamlı bir yazılımdır. Gelişmiş kontrol panelimiz sayesinde kod yazmayı bilmeseniz bile tüm yapay zeka işlemlerinizi yönetebilir, ne kadar tasarruf ettiğinizi görebilir ve sistem performansını kolayca artırabilirsiniz.",
      quote: "Vexorph sadece geliştiriciler için bir altyapı değil, son kullanıcıların da doğrudan etkileşime geçebileceği güçlü bir yazılım çözümüdür.",
      features: [
        { title: 'Erişilebilir Güç', desc: 'Üst düzey orkestrasyon, herkesin kullanabileceği basit bir arayüzle sunulur.' },
        { title: 'Ekip İşbirliği', desc: 'Tüm ekibinizi yapay zeka varlıklarını tek bir merkezden yönetmeye davet edin.' },
        { title: 'Güvenli İşlem', desc: 'Tüm yapay zeka etkileşimleriniz için kurumsal düzeyde güvenlik protokolleri.' }
      ]
    },
    routing: {
      highlight: 'Yeterli Zeka',
      title: 'Akıllı Yönlendirme Motoru',
      desc: 'Vexorph, sorularınızı daha yanıtlanmadan analiz eder. Basit soruları ucuz modellere, zor soruları ise güçlü modellere yönlendirerek bütçenizi korur ve gereksiz harcamaların önüne geçer.',
      analysis: 'Maliyet ve İçerik Analizi',
      strategic: 'Stratejik Görev',
      simple: 'Basit Görev'
    },
    features: {
      title: 'Stratejik Kontrol Merkezi',
      items: [
        { title: 'Akıllı Önbellek', desc: 'Aynı veya benzer soruları hafızasına alarak saniyeler içinde yanıtlar. Böylece yapay zeka servislerine her seferinde ödeme yapmanıza gerek kalmaz.' },
        { title: 'Öngörülü Yönlendirme', desc: 'Basit işler için pahalı modelleri kullanıp paranızı boşa harcamayın. Vexorph, işin zorluğuna göre en doğru modeli sizin yerinize seçer.' },
        { title: 'Sıfır Kesinti Garantisi', desc: 'Sistemleriniz asla kapanmaz. Bir serviste sorun çıkarsa, Vexorph anında alternatif bir servise geçerek işinizi aksatmaz.' },
        { title: 'Hızlı İşleme Teknolojisi', desc: 'Büyük ve ağır işleri küçük parçalara bölerek aynı anda işler. Saatler sürecek analizleri saniyeler içinde tamamlamanızı sağlar.' }
      ]
    },
    roi: {
      title: 'Verimsizliğin Maliyeti',
      desc: 'Her iş için en pahalı modelleri kullanmak bütçenizi hızla tüketir. İşte Vexorph kullanarak elde edeceğiniz devasa maliyet avantajı.',
      without: 'Vexorph Olmadan',
      with: 'Vexorph İle',
      pure: 'Saf GPT-4o',
      hybrid: 'Hibrit Önbellek'
    },
    comparison: {
      title: 'Neden Vexorph?',
      sub: 'Diğer sistemler sadece işin yapılmasına odaklanırken, Vexorph işin en hızlı ve en düşük maliyetle bitirilmesini sağlar.',
      agents: {
        title: 'Diğer Sistemler',
        items: ['Yüksek Token Maliyeti', 'Yüksek Gecikme Süreleri', 'Belirli Modellere Bağımlılık']
      },
      vexorph: {
        title: 'Vexorph Platformu',
        items: ['Minimum Maliyet Odaklı', 'Yıldırım Hızında Yanıtlar', '%100 Kesintisiz Altyapı']
      }
    },
    footer: {
      copy: '© 2024 VEXORPH. Üretim ölçeğinde akıllı orkestrasyon sistemi.'
    }
  }
};

const MODELS = [
  {
    name: 'OpenAI GPT-4o',
    icon: (
      <svg viewBox="0 0 24 24" width="24" height="24" fill="currentColor">
        <path d="M22.2819 9.8211a5.9847 5.9847 0 0 0-.5157-4.9108 6.0462 6.0462 0 0 0-6.5098-2.9A6.0651 6.0651 0 0 0 4.9807 4.1818a5.9847 5.9847 0 0 0-3.9977 2.9 6.0462 6.0462 0 0 0 .7427 7.0966 5.98 5.98 0 0 0 .511 4.9107 6.051 6.051 0 0 0 6.5146 2.9001A5.9847 5.9847 0 0 0 13.2599 24a6.0462 6.0462 0 0 0 5.4715-3.21 5.9847 5.9847 0 0 0 3.9929-2.9001 6.0462 6.0462 0 0 0-.4424-8.0688Zm-15.011 5.5684v-4.1026l3.5414-2.0354v4.1026ZM12 14.1837l-3.5414-2.0354 3.5414-2.0355 3.5414 2.0355Zm1.47-7.6038v4.1026l-3.5414-2.0354V4.5446ZM7.1685 10.7437 3.627 8.7083l3.5415-2.0354 3.5414 2.0354Zm13.2045 4.5479-3.5414 2.0354-3.5414-2.0354 3.5414-2.0355ZM15.353 7.6433v4.1026l3.5415-2.0354V5.6079Zm-1.5034 6.7454 3.5414 2.0355-3.5414 2.0354v-4.0709Z" />
      </svg>
    )
  },
  {
    name: 'Anthropic Claude 3.5',
    icon: (
      <svg viewBox="0 0 24 24" width="24" height="24" fill="currentColor">
        <path d="M11.5 2L9 8h6l-2.5-6zm-5 13l-3 7h3.5l1.5-3.5h7L17 22h3.5l-3-7H6.5zM12 14l-1.5 3.5h3L12 14z" />
      </svg>
    )
  },
  {
    name: 'Anthropic Claude 4.6',
    icon: (
      <svg viewBox="0 0 24 24" width="24" height="24" fill="currentColor">
        <path d="M11.5 2L9 8h6l-2.5-6zm-5 13l-3 7h3.5l1.5-3.5h7L17 22h3.5l-3-7H6.5zM12 14l-1.5 3.5h3L12 14z" />
      </svg>
    )
  },
  {
    name: 'Google Gemini 1.5 Pro',
    icon: (
      <svg viewBox="0 0 24 24" width="24" height="24" fill="currentColor">
        <path d="M12 0c0 6.627-5.373 12-12 12 6.627 0 12 5.373 12 12 0-6.627 5.373-12 12-12-6.627 0-12-5.373-12-12Z" />
      </svg>
    )
  },
  {
    name: 'Meta Llama 3',
    icon: (
      <svg viewBox="0 0 24 24" width="24" height="24" fill="currentColor">
        <path d="M12 24c6.627 0 12-5.373 12-12S18.627 0 12 0 0 5.373 0 12s5.373 12 12 12Zm0-22c5.523 0 10 4.477 10 10s-4.477 10-10 10S2 17.523 2 12 6.477 2 12 2Zm-2 10c0-1.105.895-2 2-2s2 .895 2 2-.895 2-2 2-2-.895-2-2Zm-4 0c0-3.314 2.686-6 6-6s6 2.686 6 6-2.686 6-6 6-6-2.686-6-6Z" />
      </svg>
    )
  },
  {
    name: 'Mistral Large',
    icon: (
      <svg viewBox="0 0 24 24" width="24" height="24" fill="currentColor">
        <path d="M3 4h4v16H3V4zm6 0h4l3 8 3-8h4v16h-4v-8l-3 6h-4V4z" />
      </svg>
    )
  },
  {
    name: 'xAI Grok',
    icon: (
      <svg viewBox="0 0 24 24" width="24" height="24" fill="currentColor">
        <path d="M18.901 1.153h3.68l-8.04 9.19L24 22.846h-7.406l-5.8-7.584-6.638 7.584H.474l8.6-9.83L0 1.154h7.594l5.243 6.932ZM17.61 20.644h2.039L6.486 3.24H4.298Z" />
      </svg>
    )
  }
];

export default function LandingPage() {
  const navigate = useNavigate();
  const heroRef = useRef(null);
  const { theme, toggleTheme } = useTheme();

  const [purchaseModalOpen, setPurchaseModalOpen] = useState(false);
  const [purchasedKey, setPurchasedKey] = useState('');
  const [purchaseLoading, setPurchaseLoading] = useState(false);
  const [purchaseError, setPurchaseError] = useState('');
  const [selectedTier, setSelectedTier] = useState(null);
  const [purchasedTier, setPurchasedTier] = useState(null);
  const [lang, setLang] = useState('en');

  const TIERS = [
    { id: 'starter', name: 'Starter', tokens: '1,000,000', tokensShort: '1M', price: '$29', icon: 'bolt', features: ['1M Credit Allocation', 'Economic Models (1x)', 'Standard Support'], checkoutUrl: 'https://vexorph.lemonsqueezy.com/checkout/buy/starter' },
    { id: 'plus', name: 'Plus', tokens: '5,000,000', tokensShort: '5M', price: '$79', icon: 'diamond', features: ['5M Credit Allocation', 'Premium Models (15x)', 'Priority Routing'], popular: true, checkoutUrl: 'https://vexorph.lemonsqueezy.com/checkout/buy/plus' },
    { id: 'pro', name: 'Pro', tokens: '10,000,000', tokensShort: '10M', price: '$149', icon: 'rocket_launch', features: ['10M Credit Allocation', 'Agent Swarm Access', 'Full Suite'], checkoutUrl: 'https://vexorph.lemonsqueezy.com/checkout/buy/pro' },
  ];

  const t = (path) => {
    const keys = path.split('.');
    let result = TRANSLATIONS[lang];
    for (const key of keys) {
      if (!result[key]) return path;
      result = result[key];
    }
    return result;
  };

  const toggleLang = () => setLang(l => l === 'en' ? 'tr' : 'en');

  const handlePurchase = () => {
    setPurchaseModalOpen(true);
    setPurchaseError('');
    setPurchasedKey('');
    setSelectedTier(null);
    setPurchasedTier(null);
  };

  const handleConfirmPurchase = async (tier) => {
    // 1. Open Lemon Squeezy Checkout
    if (window.LemonSqueezy) {
      window.LemonSqueezy.Url.Open(tier.checkoutUrl);
    } else {
      window.open(tier.checkoutUrl, '_blank');
    }

    setPurchaseLoading(true);
    setPurchaseError('');
    setPurchasedKey('');

    // 2. Simulate Payment Verification (In prod, this would wait for a webhook or status check)
    setTimeout(async () => {
      try {
        const res = await api.post('/api/purchase', { tier: tier.id });
        if (res.data.success) {
          setPurchasedKey(res.data.key);
          setPurchasedTier(tier);
          localStorage.setItem('vexorph_system_key', res.data.key);
        } else {
          setPurchaseError('Payment not verified. Please try again.');
        }
      } catch (err) {
        setPurchaseError('Verification error. Please contact support.');
      } finally {
        setPurchaseLoading(false);
      }
    }, 3500);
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
            <img src={theme === 'dark' ? logoIcon : logoIconBlack} alt="VEXORPH Logo" style={{ height: 24 }} />
            VEXORPH
          </div>
          <div className={styles.navLinks}>
            <a href="#orchestration">{t('nav.orchestration')}</a>
            <a href="#features">{t('nav.platform')}</a>
          </div>
          <div style={{ display: 'flex', gap: '16px', alignItems: 'center' }}>
            <button
              onClick={toggleLang}
              className={styles.langBtn}
              title={lang === 'en' ? 'Türkçe\'ye geç' : 'Switch to English'}
            >
              <span className="material-symbols-outlined" style={{ fontSize: '18px' }}>language</span>
              {lang.toUpperCase()}
            </button>
            <button
              onClick={toggleTheme}
              style={{ background: 'transparent', border: 'none', color: 'var(--color-on-surface)', cursor: 'pointer', display: 'flex' }}
            >
              <span className="material-symbols-outlined">
                {theme === 'light' ? 'dark_mode' : 'light_mode'}
              </span>
            </button>
            <button className={styles.loginBtn} onClick={() => navigate('/login')}>
              {t('nav.login')}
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
          <h1 className={styles.heroTitle}>
            {t('hero.title')[0]}<br />
            <span className={styles.dimText}>{t('hero.title')[1]}</span>
          </h1>

          <p className={styles.heroSub}>
            {t('hero.sub')}
          </p>

          <div className={styles.heroCtas}>
            <button className={styles.ctaPrimary} onClick={handlePurchase}>
              {t('hero.ctaPrimary')}
            </button>
          </div>

        </div>

        {/* Dashboard Analytics Mockup */}
        <div className={styles.heroVisual} id="analytics">
          <div className={styles.dashboardMockup}>
            <div style={{ padding: '16px 24px 0 24px', display: 'flex', alignItems: 'center', gap: '8px' }}>
              <span className="material-symbols-outlined" style={{ fontSize: '16px', color: 'var(--color-primary)' }}>public</span>
              <span style={{ fontSize: '12px', fontFamily: 'var(--font-mono)', color: 'var(--color-on-surface-muted)', letterSpacing: '0.1em' }}>
                {t('mockup.worldwide')}
              </span>
            </div>
            <div className={styles.mockupBody}>
              <div className={styles.mockupRow}>
                <div className={styles.mockupCard}>
                  <span className={styles.mockupLabel}>{t('mockup.users')}</span>
                  <span className={styles.mockupValue}>1.2M+</span>
                </div>
                <div className={styles.mockupCard}>
                  <span className={styles.mockupLabel}>{t('mockup.tasks')}</span>
                  <span className={styles.mockupValue}>2.5B+</span>
                </div>
              </div>
              <div className={styles.mockupCard}>
                <span className={styles.mockupLabel}>{t('mockup.chart')}</span>
                <div className={styles.mockupChart} style={{ position: 'relative', height: '120px' }}>
                  <div style={{ position: 'absolute', top: '20%', left: 0, right: 0, borderTop: '1px dashed var(--color-outline-variant)', opacity: 0.3 }} />
                  <div style={{ position: 'absolute', top: '45%', left: 0, right: 0, borderTop: '1px dashed var(--color-outline-variant)', opacity: 0.3 }} />
                  <div style={{ position: 'absolute', top: '70%', left: 0, right: 0, borderTop: '1px dashed var(--color-outline-variant)', opacity: 0.3 }} />

                  <svg viewBox="0 0 1000 400" preserveAspectRatio="none" style={{ width: '100%', height: 'calc(100% - 20px)', position: 'relative', zIndex: 1, overflow: 'visible' }}>
                    <defs>
                      <linearGradient id="chartGradient" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="0%" stopColor="var(--color-primary)" stopOpacity="0.5" />
                        <stop offset="100%" stopColor="var(--color-primary)" stopOpacity="0.0" />
                      </linearGradient>
                      <filter id="glow" x="-20%" y="-20%" width="140%" height="140%">
                        <feGaussianBlur stdDeviation="15" result="coloredBlur" />
                        <feMerge>
                          <feMergeNode in="coloredBlur" />
                          <feMergeNode in="SourceGraphic" />
                        </feMerge>
                      </filter>
                    </defs>
                    <path d="M 0,390 C 100,390 150,380 200,380 C 300,380 350,250 400,200 C 500,150 550,80 600,60 C 750,20 850,20 1000,0 L 1000,400 L 0,400 Z" fill="url(#chartGradient)" />
                    <path d="M 0,390 C 100,390 150,380 200,380 C 300,380 350,250 400,200 C 500,150 550,80 600,60 C 750,20 850,20 1000,0" fill="none" stroke="var(--color-primary)" strokeWidth="4" vectorEffect="non-scaling-stroke" strokeLinecap="round" filter="url(#glow)" />
                  </svg>

                  {/* Year Labels */}
                  <div style={{ position: 'absolute', bottom: 0, left: 0, right: 0, display: 'flex', justifyContent: 'space-between', fontSize: '10px', color: 'var(--color-on-surface-muted)', fontFamily: 'var(--font-mono)' }}>
                    <span>2021</span>
                    <span>2022</span>
                    <span>2023</span>
                    <span>2024</span>
                    <span>2025</span>
                    <span>2026</span>
                  </div>
                </div>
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
              {model.icon}
              {model.name}
            </div>
          ))}
        </div>
      </section>

      {/* ── What is Vexorph? ── */}
      <section className={styles.aboutSection} id="about">
        <div className={styles.aboutContent}>
          <span className={styles.highlightText}>{t('about.highlight')}</span>
          <h2>{t('about.title')}</h2>
          <p className={styles.aboutText}>
            {t('about.text')}
          </p>
        </div>
      </section>

      {/* ── User-Ready Software Section ── */}
      <section className={styles.userSection}>
        <div className={styles.userContent}>
          <div className={styles.userGrid}>
            <div className={styles.userImageContainer}>
               <div className={styles.softwareBadge}>{t('userSection.badge')}</div>
               <h2>{t('userSection.title')}</h2>
               <p className={styles.dimText}>
                 {t('userSection.desc')}
               </p>
               <div className={styles.featureQuote}>
                 {t('userSection.quote')}
               </div>
            </div>
            <div className={styles.userFeatures}>
               <div className={styles.uFeature}>
                  <span className="material-symbols-outlined">auto_awesome</span>
                  <div>
                    <h4>{t('userSection.features.0.title')}</h4>
                    <p>{t('userSection.features.0.desc')}</p>
                  </div>
               </div>
               <div className={styles.uFeature}>
                  <span className="material-symbols-outlined">group</span>
                  <div>
                    <h4>{t('userSection.features.1.title')}</h4>
                    <p>{t('userSection.features.1.desc')}</p>
                  </div>
               </div>
               <div className={styles.uFeature}>
                  <span className="material-symbols-outlined">monitoring</span>
                  <div>
                    <h4>{t('userSection.features.2.title')}</h4>
                    <p>{t('userSection.features.2.desc')}</p>
                  </div>
               </div>
            </div>
          </div>
        </div>
      </section>

      {/* ── Architecture Flow ── */}
      <section className={styles.flowSection} id="orchestration">
        <div className={styles.flowHeader}>
          <span className={styles.highlightText}>{t('routing.highlight')}</span>
          <h2>{t('routing.title')}</h2>
          <p className={styles.dimText}>{t('routing.desc')}</p>
        </div>

        <div className={styles.flowDiagram}>
          <div className={styles.flowNode}>
            <img
              src={theme === 'dark' ? logoIcon : logoIconBlack}
              alt="Vexorph"
              style={{ width: 32, height: 32, marginBottom: 12, objectFit: 'contain' }}
            />
            <h3>Vexorph</h3>
          </div>
          <div className={styles.flowArrow} />
          <div className={styles.flowNode} style={{ borderColor: 'var(--color-primary)' }}>
            <span className="material-symbols-outlined" style={{ fontSize: 32, color: 'var(--color-primary)', marginBottom: 12 }}>token</span>
            <h3>{t('routing.title')}</h3>
            <span className={styles.dimText}>{t('routing.analysis')}</span>
          </div>
          <div className={styles.flowArrow} />
          <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
            <div className={styles.flowNode} style={{ padding: '16px' }}>
              <span className={styles.highlightText}>{t('routing.strategic')}</span>
              <h4>GPT-4o / Claude 3.5</h4>
            </div>
            <div className={styles.flowNode} style={{ padding: '16px', background: 'var(--color-surface)' }}>
              <span className={styles.highlightText} style={{ color: 'var(--color-success)' }}>{t('routing.simple')}</span>
              <h4>Gemini 2.5 Flash</h4>
            </div>
          </div>
        </div>
      </section>

      {/* ── Features ── */}
      <section className={styles.features} id="features">
        <div className={styles.sectionHeader} style={{ textAlign: 'center', marginBottom: '64px' }}>
          <h2>{t('features.title')}</h2>
        </div>
        <div className={styles.bentoGrid}>
          {t('features.items').map((item, i) => (
            <div
              key={item.title}
              className={`${styles.bentoCard} ${i === 0 ? styles.bentoWide : ''}`}
            >
              <span className="material-symbols-outlined" style={{ fontSize: 36, fontVariationSettings: "'FILL' 0" }}>
                {['speed', 'route', 'shield', 'schema'][i]}
              </span>
              <h3>{item.title}</h3>
              <p>{item.desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* ── ROI Donut Charts ── */}
      <section className={styles.roiSection} id="roi">
        <div className={styles.roiHeader}>
          <h2>{t('roi.title')}</h2>
          <p className={styles.dimText}>
            {t('roi.desc')}
          </p>
        </div>
        <div className={styles.roiGrid}>
          {/* Without Vexorph */}
          <div className={`${styles.donutWrapper} ${styles.donutError}`}>
            <h3 className={styles.donutTitle}>{t('roi.without')}</h3>
            <div style={{ position: 'relative', width: '200px', height: '200px' }}>
              <svg className={styles.donutSvg} viewBox="0 0 200 200">
                <circle className={styles.donutCircleBg} cx="100" cy="100" r="80" />
                <circle
                  className={styles.donutCircleFg}
                  cx="100" cy="100" r="80"
                  strokeDasharray="502.6"
                  strokeDashoffset="0"
                />
              </svg>
              <div className={styles.donutCenter}>
                <span className={styles.donutValue}>$15.00</span>
                <span className={styles.donutLabel}>{t('roi.pure')}</span>
              </div>
            </div>
          </div>
 
          {/* With Vexorph */}
          <div className={`${styles.donutWrapper} ${styles.donutSuccess}`}>
            <h3 className={styles.donutTitle}>{t('roi.with')}</h3>
            <div style={{ position: 'relative', width: '200px', height: '200px' }}>
              <svg className={styles.donutSvg} viewBox="0 0 200 200">
                <circle className={styles.donutCircleBg} cx="100" cy="100" r="80" />
                <circle
                  className={styles.donutCircleFg}
                  cx="100" cy="100" r="80"
                  strokeDasharray="502.6"
                  strokeDashoffset="448"
                />
              </svg>
              <div className={styles.donutCenter}>
                <span className={styles.donutValue}>$1.63</span>
                <span className={styles.donutLabel}>{t('roi.hybrid')}</span>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* ── Comparison Section ── */}
      <section className={styles.comparisonSection}>
        <div className={styles.comparisonHeader}>
          <h2>{t('comparison.title')}</h2>
          <p className={styles.dimText}>
            {t('comparison.sub')}
          </p>
        </div>
        <div className={styles.comparisonGrid}>
          <div className={styles.compCard}>
            <h3>{t('comparison.agents.title')}</h3>
            <ul>
              {t('comparison.agents.items').map(item => (
                <li key={item}><span className="material-symbols-outlined">close</span> {item}</li>
              ))}
            </ul>
          </div>
          <div className={`${styles.compCard} ${styles.compCardActive}`}>
            <h3>{t('comparison.vexorph.title')}</h3>
            <ul>
              {t('comparison.vexorph.items').map(item => (
                <li key={item}><span className="material-symbols-outlined">check</span> {item}</li>
              ))}
            </ul>
          </div>
        </div>
      </section>

      {/* ── Purchase Modal ── */}
      {purchaseModalOpen && (
        <div className={styles.modalOverlay}>
          <div className={styles.modal} style={{ maxWidth: purchasedKey ? 480 : 720 }}>
            <button className={styles.closeBtn} onClick={() => setPurchaseModalOpen(false)}>
              <span className="material-symbols-outlined">close</span>
            </button>

            <div className={styles.modalContent}>
              {purchasedKey ? (
                /* ── Key Generated ── */
                <>
                  <span className="material-symbols-outlined" style={{ fontSize: 48, color: 'var(--color-success)' }}>
                    check_circle
                  </span>
                  <h2 className={styles.modalTitle}>Key Activated</h2>
                  <p className={styles.dimText}>
                    Your <strong>{purchasedTier?.name}</strong> key is ready — <strong>{purchasedTier?.tokens}</strong> tokens allocated.
                  </p>
                  <div className={styles.keyBox}>{purchasedKey}</div>
                  <button className={styles.ctaPrimary} onClick={() => navigate('/login')} style={{ width: '100%' }}>
                    Proceed to Dashboard
                  </button>
                </>
              ) : (
                /* ── Tier Selection ── */
                <>
                  <span className="material-symbols-outlined" style={{ fontSize: 48, color: 'var(--color-primary)' }}>
                    vpn_key
                  </span>
                  <h2 className={styles.modalTitle}>Choose Your Plan</h2>
                  <p className={styles.dimText}>
                    Select a token tier for your system key. Each key is provisioned with a fixed token budget.
                  </p>

                  {purchaseError && <div className={styles.errorBox}>{purchaseError}</div>}

                  <div className={styles.tierGrid}>
                    {TIERS.map(tier => (
                      <button
                        key={tier.id}
                        className={`${styles.tierCard} ${tier.popular ? styles.tierPopular : ''} ${selectedTier?.id === tier.id ? styles.tierSelected : ''}`}
                        onClick={() => setSelectedTier(tier)}
                        disabled={purchaseLoading}
                      >
                        {tier.popular && <span className={styles.popularBadge}>POPULAR</span>}
                        <span className="material-symbols-outlined" style={{ fontSize: 28 }}>{tier.icon}</span>
                        <span className={styles.tierName}>{tier.name}</span>
                        <span className={styles.tierTokens}>{tier.tokensShort} Tokens</span>
                        <span className={styles.tierPrice}>{tier.price}</span>
                        <ul className={styles.tierFeatures}>
                          {tier.features.map(f => (
                            <li key={f}>
                              <span className="material-symbols-outlined" style={{ fontSize: 14 }}>check</span>
                              {f}
                            </li>
                          ))}
                        </ul>
                      </button>
                    ))}
                  </div>

                  <button
                    className={styles.ctaPrimary}
                    style={{ width: '100%', opacity: selectedTier ? 1 : 0.5 }}
                    disabled={!selectedTier || purchaseLoading}
                    onClick={() => selectedTier && handleConfirmPurchase(selectedTier)}
                  >
                    {purchaseLoading ? 'Provisioning...' : selectedTier ? `Get ${selectedTier.name} Key` : 'Select a Plan'}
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
          <img src={theme === 'dark' ? logoIcon : logoIconBlack} alt="VEXORPH Logo" style={{ height: 20 }} />
          <span>VEXORPH</span>
        </div>
        <p className={styles.footerCopy}>{t('footer.copy')}</p>
      </footer>
    </div>
  );
}
