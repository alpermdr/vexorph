import React, { createContext, useContext, useState, useEffect } from 'react';

const LanguageContext = createContext();

export const TRANSLATIONS = {
  tr: {
    // AppShell Sidebar & Header
    brand: 'VEXORPH',
    newChat: 'Yeni sohbet',
    searchPlaceholder: 'Sohbetlerde ara...',
    navSection: 'Gezinme',
    recentChatsSection: 'Son Sohbetler',
    noChats: 'Henüz sohbet yok',
    noChatsFound: 'Sohbet bulunamadı',
    navChat: 'Sohbet',
    navCluster: 'Cluster Orchestrator',
    navTeam: 'Ekip Modu',
    navSettings: 'Ayarlar',
    lightTheme: 'Açık Tema',
    darkTheme: 'Karanlık Tema',
    versionBadge: 'Open Source AI v1.0',
    collapseMenu: 'Menüyü Daralt',
    expandMenu: 'Menüyü Genişlet',
    openMenu: 'Menüyü Aç',
    untitledChat: 'Yeni Sohbet',
    pin: 'Sabitle',
    unpin: 'Sabitlemeyi Kaldır',
    delete: 'Sil',
    deleteConfirm: 'Bu sohbeti silmek istediğinize emin misiniz?',

    // Model Selector
    autoSelectModel: 'Vexorph AI (Otomatik Seçim)',
    groupAuto: 'Otomatik',
    groupPowerful: 'Güçlü Modeller',
    groupBalanced: 'Dengeli Modeller',
    groupFast: 'Hızlı Modeller',

    // Router Logic
    routerFast: 'Hızlı',
    routerBalanced: 'Dengeli',
    routerQuality: 'Kalite',
    routerFastTooltip: 'Maliyet ve Hız Odaklı Otomatik Yönlendirme',
    routerBalancedTooltip: 'Dengeli Model Seçimi',
    routerQualityTooltip: 'En Yüksek Kalitede Model Seçimi',

    // Save Status
    statusSaved: 'Kaydedildi',
    statusSaving: 'Kaydediliyor',

    // Chat Page Welcome Screen
    welcomeTitle: 'Merhaba, Ben Vexorph AI',
    welcomeSubtitle: 'Yapay zeka modellerini akıllıca yönlendiren, LLM harcamalarını düşüren ve yüksek performanslı yanıtlar üreten açık kaynak orkestrasyon sistemine hoş geldin. Başlamak için bir konu seçebilir veya sorunu yazabilirsin.',

    // Suggestions Cards
    sugg1Title: 'Akıllı Model Yönlendirmesi',
    sugg1Desc: 'Görev karmaşıklığına göre en uygun LLM modelini (Claude, GPT-4o, Llama) otomatik seç.',
    sugg1Prompt: 'Vexorph akıllı router sisteminin çalışma mantığını ve model seçim kriterlerini detaylı açıkla.',

    sugg2Title: 'Semantik Cache & Ön Bellek',
    sugg2Desc: 'Sık sorulan soruları bellekten anında yanıtlayıp API maliyetlerini ve gecikmeyi düşür.',
    sugg2Prompt: 'Vexorph semantik cache ve vector database entegrasyonu ile LLM maliyetlerini nasıl %60 düşürür?',

    sugg3Title: 'Çoklu Model Cluster (MPDE)',
    sugg3Desc: 'Karmaşık hedefleri adımlara bölüp Parser, Agent ve Presenter uzman modellerine dağıt.',
    sugg3Prompt: 'Bana MPDE cluster mimarisi için örnek bir proje planlama iş akışı oluştur.',

    sugg4Title: 'Otonom Ekip İş Birliği',
    sugg4Desc: 'Planlayıcı, Kodlayıcı ve İncelemeci yapay zeka ajanlarını sıralı boru hattında çalıştır.',
    sugg4Prompt: 'Ekip modunda çalışan otonom AI ajanlarının boru hattı mimarisini adım adım göster.',

    // Chat Page Input
    inputPlaceholder: "Vexorph'a bir şey sor... (Shift+Enter ile yeni satır)",
    sendTitle: 'Gönder',
    inputFooter: 'Vexorph AI açık kaynak akıllı LLM yönlendirme ve orkestrasyon altyapısını kullanır.',

    // Language Toggle Label
    languageLabel: 'English',
  },
  en: {
    // AppShell Sidebar & Header
    brand: 'VEXORPH',
    newChat: 'New chat',
    searchPlaceholder: 'Search chats...',
    navSection: 'Navigation',
    recentChatsSection: 'Recent Chats',
    noChats: 'No chats yet',
    noChatsFound: 'No chats found',
    navChat: 'Chat',
    navCluster: 'Cluster Orchestrator',
    navTeam: 'Team Mode',
    navSettings: 'Settings',
    lightTheme: 'Light Theme',
    darkTheme: 'Dark Theme',
    versionBadge: 'Open Source AI v1.0',
    collapseMenu: 'Collapse Menu',
    expandMenu: 'Expand Menu',
    openMenu: 'Open Menu',
    untitledChat: 'New Chat',
    pin: 'Pin',
    unpin: 'Unpin',
    delete: 'Delete',
    deleteConfirm: 'Are you sure you want to delete this chat?',

    // Model Selector
    autoSelectModel: 'Vexorph AI (Auto Select)',
    groupAuto: 'Automatic',
    groupPowerful: 'Powerful Models',
    groupBalanced: 'Balanced Models',
    groupFast: 'Fast Models',

    // Router Logic
    routerFast: 'Fast',
    routerBalanced: 'Balanced',
    routerQuality: 'Quality',
    routerFastTooltip: 'Cost and Speed Focused Auto Routing',
    routerBalancedTooltip: 'Balanced Model Selection',
    routerQualityTooltip: 'Highest Quality Model Selection',

    // Save Status
    statusSaved: 'Saved',
    statusSaving: 'Saving',

    // Chat Page Welcome Screen
    welcomeTitle: "Hello, I'm Vexorph AI",
    welcomeSubtitle: 'Welcome to the open-source orchestration system that intelligently routes AI models, lowers LLM expenses, and generates high-performance responses. Select a topic or type your query to start.',

    // Suggestions Cards
    sugg1Title: 'Smart Model Routing',
    sugg1Desc: 'Automatically select the best LLM model (Claude, GPT-4o, Llama) based on task complexity.',
    sugg1Prompt: 'Explain in detail the working logic and model selection criteria of Vexorph smart router.',

    sugg2Title: 'Semantic Cache & Memory',
    sugg2Desc: 'Answer frequently asked questions instantly from cache to drop API cost and latency.',
    sugg2Prompt: 'How does Vexorph reduce LLM costs by 60% using semantic cache and vector database integration?',

    sugg3Title: 'Multi-Model Cluster (MPDE)',
    sugg3Desc: 'Decompose complex goals into steps and distribute to Parser, Agent, and Presenter expert models.',
    sugg3Prompt: 'Create an example project planning workflow for the MPDE cluster architecture.',

    sugg4Title: 'Autonomous Team Collaboration',
    sugg4Desc: 'Run Planner, Coder, and Reviewer AI agents in a sequential pipeline.',
    sugg4Prompt: 'Show step-by-step the pipeline architecture of autonomous AI agents working in Team mode.',

    // Chat Page Input
    inputPlaceholder: 'Ask Vexorph something... (Shift+Enter for new line)',
    sendTitle: 'Send',
    inputFooter: 'Vexorph AI utilizes an open-source smart LLM routing and orchestration infrastructure.',

    // Language Toggle Label
    languageLabel: 'Türkçe',
  },
};

export function LanguageProvider({ children }) {
  const [lang, setLang] = useState(() => localStorage.getItem('vexorph.lang') || 'tr');

  useEffect(() => {
    localStorage.setItem('vexorph.lang', lang);
  }, [lang]);

  const toggleLanguage = () => {
    setLang(prev => (prev === 'tr' ? 'en' : 'tr'));
  };

  const t = (key) => TRANSLATIONS[lang]?.[key] || TRANSLATIONS['tr']?.[key] || key;

  return (
    <LanguageContext.Provider value={{ lang, setLang, toggleLanguage, t }}>
      {children}
    </LanguageContext.Provider>
  );
}

export function useLanguage() {
  return useContext(LanguageContext);
}
