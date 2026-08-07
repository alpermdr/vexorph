import React, { useState, useEffect, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import styles from './LandingPage.module.css';

const MODELS = [
  'OpenAI GPT-4o',
  'Claude 4.6',
  'Gemini 2.5 Pro',
  'DeepSeek',
  'Llama 3.3',
  'Gemini Flash',
];

const MODULES = [
  {
    icon: 'forum',
    title: 'Chat',
    desc: 'Anlık mesajlaşma ve akıllı model seçimi ile güçlendirilmiş sohbet arayüzü.',
    features: [
      'Otomatik model yönlendirme (Router Logic)',
      'Semantik cache ile hızlı yanıt',
      'Markdown ve kod bloğu desteği',
      'Sohbet geçmişi ve sabitleme',
      'Maliyet / Kalite / Hız optimizasyonu',
    ],
  },
  {
    icon: 'hub',
    title: 'Cluster Orchestrator',
    desc: 'MPDE mimarisi ile karmaşık hedefleri adımlara bölüp uzman modellere dağıtan çoklu model sistemi.',
    features: [
      'Parser → Agent → Presenter pipeline',
      'Her adım için farklı model seçimi',
      'Otomatik adım analizi ve bölme',
      'Tek final çıktı üretimi',
      'Gerçek zamanlı ilerleme takibi',
    ],
  },
  {
    icon: 'groups',
    title: 'Team Mode',
    desc: 'Planlayıcı, üretici ve gözden geçirici yapay zeka ajanlarının sıralı boru hattında çalıştığı otonom ekip sistemi.',
    features: [
      'Planner → Builder → Reviewer akışı',
      'Her ajan için bağımsız model',
      'İteratif iyileştirme döngüsü',
      'Otomatik kalite kontrolü',
      'Detaylı çıktı raporlama',
    ],
  },
  {
    icon: 'settings',
    title: 'Ayarlar',
    desc: 'API anahtarları, model tercihleri ve sistem yapılandırmasını tek panelden yönetin.',
    features: [
      'Çoklu API key yönetimi',
      'Provider bazlı konfigürasyon',
      'Tema ve dil tercihleri',
      'Hızlı erişim bağlantıları',
      'Sağlayıcı durum bilgisi',
    ],
  },
];

const STATS = [
  { value: '7+', label: 'Desteklenen Model', icon: 'memory' },
  { value: '%60', label: 'Maliyet Tasarrufu', icon: 'payments' },
  { value: '<2s', label: 'Cache Yanıt Süresi', icon: 'speed' },
  { value: '∞', label: 'Token Limiti', icon: 'all_inclusive' },
];

const TECH_STACK = [
  { name: 'React + Vite', desc: 'Modern frontend framework ile hızlı geliştirme ve HMR desteği', icon: 'code' },
  { name: 'FastAPI', desc: 'Yüksek performanslı Python backend, async/await ve otomatik API dökümantasyonu', icon: 'api' },
  { name: 'SQLite + Vector DB', desc: 'Hafif veritabanı ile semantik arama ve cache altyapısı', icon: 'database' },
  { name: 'Docker Ready', desc: 'Tek komut ile ayağa kalkan konteyner mimarisi, CI/CD uyumlu', icon: 'deployed_code' },
  { name: 'Multi-Provider', desc: 'OpenAI, Anthropic, Google, Groq, DeepSeek entegrasyonu', icon: 'hub' },
  { name: 'Açık Kaynak', desc: 'MIT lisansı, topluluk katkısına açık, şeffaf geliştirme süreci', icon: 'lock_open' },
];

const FLOW_STEPS = [
  {
    step: '01',
    icon: 'terminal',
    title: 'İstem & Girdi Analizi',
    badge: 'Girdi Katmanı',
    desc: 'Kullanıcının yazdığı istem anında tokenize edilir, görev tipi ve dil tespiti yapılarak boru hattına yönlendirilir.',
    metrics: ['Token Sayımı: Auto', 'Görev Sınıfı: Analiz Ediliyor', 'Gecikme: ~1ms'],
    tags: ['Prompt Parsing', 'Token Control']
  },
  {
    step: '02',
    icon: 'bolt',
    title: 'Semantik Cache Kontrolü',
    badge: 'Vektör Arama',
    desc: 'İstem vektörleştirilip cache havuzunda aranır. Eşleşme durumunda LLM çağrılmadan milisaniyeler içinde yanıt döner.',
    metrics: ['Cache Hit Rate: %60+', 'Gecikme: <2ms', 'Maliyet Tasarrufu: %100'],
    tags: ['Vector Search', 'Zero API Cost']
  },
  {
    step: '03',
    icon: 'alt_route',
    title: 'Akıllı Heuristic Router',
    badge: 'Orkestrasyon Motoru',
    desc: 'Cache miss durumunda görevin zorluğu hesaplanır. Basit sorularda Flash modeller, derin mantıkta GPT-4o/Claude seçilir.',
    metrics: ['Karar Süresi: ~5ms', 'Model Seçimi: Dynamic', 'Maliyet Optim: Max'],
    tags: ['Smart Routing', 'Cost Optimization']
  },
  {
    step: '04',
    icon: 'auto_awesome',
    title: 'LLM Cluster ve Sentez',
    badge: 'Çıktı Katmanı',
    desc: 'Seçilen yapay zeka modelinden gelen yanıt filtrelenir, markdown biçimlendirmesi yapılır ve kullanıcıya canlı aktarılır.',
    metrics: ['Güvenilirlik: %99.9', 'Format: Markdown/Code', 'Cache Update: Auto'],
    tags: ['LLM Execution', 'Response Synthesis']
  }
];

export default function LandingPage() {
  const navigate = useNavigate();
  const [activeNav, setActiveNav] = useState('');
  const isClickScrolling = useRef(false);

  useEffect(() => {
    const handleScroll = () => {
      if (isClickScrolling.current) return;

      const modulesEl = document.getElementById('modules');
      const techEl = document.getElementById('tech');
      const flowEl = document.getElementById('flow');

      if (!modulesEl || !techEl || !flowEl) return;

      const scrollPos = window.scrollY + 200; // Offset for header

      const modulesTop = modulesEl.offsetTop;
      const techTop = techEl.offsetTop;
      const flowTop = flowEl.offsetTop;

      if (scrollPos >= flowTop) {
        setActiveNav('flow');
      } else if (scrollPos >= techTop) {
        setActiveNav('tech');
      } else if (scrollPos >= modulesTop) {
        setActiveNav('modules');
      } else {
        setActiveNav(''); // Above modules -> no button is active
      }
    };

    window.addEventListener('scroll', handleScroll, { passive: true });
    handleScroll();

    return () => window.removeEventListener('scroll', handleScroll);
  }, []);

  const scrollToSection = (id) => {
    setActiveNav(id);
    isClickScrolling.current = true;
    document.getElementById(id)?.scrollIntoView({ behavior: 'smooth' });
    setTimeout(() => {
      isClickScrolling.current = false;
    }, 800);
  };

  return (
    <div className={styles.root}>
      <nav className={styles.nav}>
        <div className={styles.navInner}>
          <div className={styles.brand}>
            <img src="/logo_icon.png" alt="Vexorph Logo" className={styles.vLogoImg} />
            VEXORPH
          </div>
          <div className={styles.navLinks}>
            <a 
              href="#modules" 
              className={activeNav === 'modules' ? styles.navLinkActive : ''}
              onClick={(e) => { e.preventDefault(); scrollToSection('modules'); }}
            >
              Modüller
            </a>
            <a 
              href="#tech" 
              className={activeNav === 'tech' ? styles.navLinkActive : ''}
              onClick={(e) => { e.preventDefault(); scrollToSection('tech'); }}
            >
              Teknoloji
            </a>
            <a 
              href="#flow" 
              className={activeNav === 'flow' ? styles.navLinkActive : ''}
              onClick={(e) => { e.preventDefault(); scrollToSection('flow'); }}
            >
              Mimari Akış
            </a>
          </div>
          <div style={{ display: 'flex', gap: 16, alignItems: 'center' }}>
            <button className={styles.loginBtn} onClick={() => navigate('/dashboard/chat')}>
              Çalışma Alanı
            </button>
          </div>
        </div>
      </nav>

      {/* HERO */}
      <section className={styles.hero}>
        <div className={styles.glow1} />
        <div className={styles.glow2} />
        <div className={styles.dotGrid} />

        <div className={styles.heroContent}>
          <h1 className={styles.heroTitle}>
            Akıllı LLM
            <br />
            <span className={styles.dimText}>Orkestrasyon Platformu</span>
          </h1>
          <p className={styles.heroSub}>
            Vexorph, birden fazla yapay zeka modelini tek bir arayüzden yönetmenizi sağlayan
            açık kaynak orkestrasyon platformudur. Akıllı yönlendirme, semantik cache,
            çoklu model cluster ve otonom ekip modu ile AI maliyetlerinizi düşürürken
            yanıt kalitesini artırın.
          </p>
          <div className={styles.heroCtas}>
            <button className={styles.ctaPrimary} onClick={() => navigate('/dashboard/chat')}>
              <span className="material-symbols-outlined" style={{ fontSize: 20 }}>rocket_launch</span>
              Hemen Başla
            </button>
            <button
              className={styles.ctaSecondary}
              onClick={() => document.getElementById('modules')?.scrollIntoView({ behavior: 'smooth' })}
            >
              Modülleri Keşfet
            </button>
          </div>
        </div>

        <div className={styles.heroVisual}>
          <div className={styles.aiSymbolContainer}>
            <div className={styles.aiCoreWrapper}>
              <div className={styles.orbitRing3} />
              <div className={styles.orbitRing2} />
              <div className={styles.orbitRing1} />
              <div className={styles.aiCoreSphere}>
                <span className={`material-symbols-outlined ${styles.aiCoreIcon}`}>
                  neurology
                </span>
              </div>
            </div>

            <div className={styles.floatingBadge1}>
              <span className="material-symbols-outlined" style={{ fontSize: 16, color: '#818cf8' }}>bolt</span>
              <span>Semantik Cache</span>
            </div>

            <div className={styles.floatingBadge2}>
              <span className="material-symbols-outlined" style={{ fontSize: 16, color: '#a855f7' }}>alt_route</span>
              <span>Akıllı Yönlendirici</span>
            </div>
          </div>
        </div>
      </section>

      {/* MARQUEE */}
      <section className={styles.marqueeSection}>
        <div className={styles.marqueeContent}>
          {[...MODELS, ...MODELS, ...MODELS].map((model, index) => (
            <div key={`${model}-${index}`} className={styles.marqueeItem}>
              <span className="material-symbols-outlined">memory</span>
              {model}
            </div>
          ))}
        </div>
      </section>

      {/* STATS */}
      <section className={styles.statsSection}>
        <div className={styles.statsGrid}>
          {STATS.map((s) => (
            <div key={s.label} className={styles.statCard}>
              <span className={`material-symbols-outlined ${styles.statIcon}`}>{s.icon}</span>
              <span className={styles.statValue}>{s.value}</span>
              <span className={styles.statLabel}>{s.label}</span>
            </div>
          ))}
        </div>
      </section>

      {/* ABOUT */}
      <section className={styles.aboutSection}>
        <div className={styles.aboutContent}>
          <span className={styles.highlightText}>Açık Kaynak Sürüm</span>
          <h2>Vexorph Nedir?</h2>
          <p className={styles.aboutText}>
            Vexorph, birden fazla LLM sağlayıcısını (OpenAI, Anthropic, Google, Groq, DeepSeek)
            tek bir akıllı katman üzerinden yöneten <strong>açık kaynak orkestrasyon platformudur</strong>.
            Geleneksel yaklaşımda her API çağrısı tek bir modele sabitlenirken, Vexorph'un
            akıllı router sistemi görev karmaşıklığını analiz ederek en uygun modeli otomatik seçer.
          </p>
          <p className={styles.aboutText}>
            <strong>Semantik cache</strong> altyapısı, benzer soruları vektör benzerliği ile tespit ederek
            daha önce yanıtlanmış sorulara milisaniyeler içinde cevap verir — API maliyetlerini
            %60'a kadar düşürür. <strong>MPDE Cluster</strong> mimarisi karmaşık görevleri adımlara bölerek
            her adımı uzman bir modele atarken, <strong>Team Mode</strong> birden fazla AI ajanını
            planlayıcı-üretici-denetleyici rollerinde sıralı çalıştırır.
          </p>
          <p className={styles.aboutText}>
            Bu açık kaynak sürümde hesap sistemi, token limiti ve ödeme katmanı <strong>tamamen kaldırılmıştır</strong>.
            Tüm modüller doğrudan kullanıma açıktır.
          </p>
        </div>
      </section>

      {/* MODULES */}
      <section id="modules" className={styles.features}>
        <div style={{ textAlign: 'center', marginBottom: 56 }}>
          <span className={styles.highlightText}>Hazır Modüller</span>
          <h2 style={{ fontSize: '2.8rem', margin: '12px 0 8px' }}>Tam İşlevsel Arayüzler</h2>
          <p style={{ color: 'var(--color-on-surface-muted)', fontSize: 17, maxWidth: 700, margin: '0 auto', lineHeight: 1.7 }}>
            Her modül kendi arayüzü, backend API'si ve veri katmanıyla birlikte çalışır.
            Tek tıkla erişim, sıfır konfigürasyon.
          </p>
        </div>

        <div className={styles.bentoGrid}>
          {MODULES.map((mod) => (
            <div key={mod.title} className={styles.bentoCard}>
              <span className="material-symbols-outlined" style={{ fontSize: 40, color: 'var(--color-primary)' }}>
                {mod.icon}
              </span>
              <h3>{mod.title}</h3>
              <p>{mod.desc}</p>
              <ul className={styles.moduleFeatureList}>
                {mod.features.map((f) => (
                  <li key={f}>
                    <span className="material-symbols-outlined" style={{ fontSize: 16, color: 'var(--color-success)' }}>check_circle</span>
                    {f}
                  </li>
                ))}
              </ul>
            </div>
          ))}
        </div>
      </section>

      {/* TECH STACK */}
      <section id="tech" className={styles.techSection}>
        <div style={{ textAlign: 'center', marginBottom: 56 }}>
          <span className={styles.highlightText}>Teknoloji Altyapısı</span>
          <h2 style={{ fontSize: '2.8rem', margin: '12px 0 8px', fontFamily: 'var(--font-headline)' }}>Modern ve Üretim Hazır</h2>
          <p style={{ color: 'var(--color-on-surface-muted)', fontSize: 17, maxWidth: 700, margin: '0 auto', lineHeight: 1.7 }}>
            Vexorph, endüstri standardı teknolojiler üzerine inşa edilmiştir.
            Her katman performans, güvenilirlik ve genişletilebilirlik için optimize edilmiştir.
          </p>
        </div>
        <div className={styles.techGrid}>
          {TECH_STACK.map((t) => (
            <div key={t.name} className={styles.techCard}>
              <div className={styles.techIconWrap}>
                <span className="material-symbols-outlined">{t.icon}</span>
              </div>
              <h4>{t.name}</h4>
              <p>{t.desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* ARCHITECTURE FLOW */}
      <section id="flow" className={styles.flowSection}>
        <div className={styles.flowHeader}>
          <span className={styles.highlightText}>Mimari Akış</span>
          <h2>Vexorph Nasıl Çalışır?</h2>
          <p className={styles.flowSubtitle}>
            Uçtan uca yüksek performanslı akıllı yapay zeka orkestrasyon boru hattı
          </p>
        </div>

        <div className={styles.modernFlowContainer}>
          {/* Animated Connecting Laser Energy Beam Line */}
          <div className={styles.energyBeamLine}>
            <div className={styles.energyBeamPulse} />
          </div>

          {/* 4 Pipeline Step Cards */}
          <div className={styles.flowGrid}>
            {FLOW_STEPS.map((item) => (
              <div key={item.step} className={styles.flowCard}>
                <div className={styles.flowCardTop}>
                  <span className={styles.stepBadge}>{item.step}</span>
                  <span className={styles.flowBadgeTag}>{item.badge}</span>
                </div>

                <div className={styles.flowIconBox}>
                  <span className="material-symbols-outlined">{item.icon}</span>
                </div>

                <h3 className={styles.flowCardTitle}>{item.title}</h3>
                <p className={styles.flowCardDesc}>{item.desc}</p>

                <div className={styles.flowTags}>
                  {item.tags.map(t => (
                    <span key={t} className={styles.flowTagPill}>{t}</span>
                  ))}
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* CTA */}
      <section className={styles.ctaSection}>
        <div className={styles.ctaContent}>
          <h2>Hemen Kullanmaya Başlayın</h2>
          <p>Kayıt yok, limit yok, ödeme yok. Açık kaynak gücünü keşfedin.</p>
          <button className={styles.ctaPrimary} onClick={() => navigate('/dashboard/chat')}>
            <span className="material-symbols-outlined" style={{ fontSize: 20 }}>rocket_launch</span>
            Chat'e Git
          </button>
        </div>
      </section>

      {/* FOOTER */}
      <footer className={styles.footer}>
        <div className={styles.footerInner}>
          <div className={styles.footerBrand}>
            <img src="/logo_icon.png" alt="Vexorph Logo" className={styles.vLogoImg} />
            <span>VEXORPH</span>
          </div>
          <div className={styles.footerLinks}>
            <a href="#modules">Modüller</a>
            <a href="#tech">Teknoloji</a>
            <a href="#flow">Mimari Akış</a>
            <a href="https://github.com" target="_blank" rel="noreferrer">GitHub</a>
          </div>
        </div>
        <p className={styles.footerCopy}>© 2026 VEXORPH. Açık kaynak sürüm. MIT Lisansı.</p>
      </footer>
    </div>
  );
}
