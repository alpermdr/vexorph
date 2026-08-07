import React, { useState, useEffect, useCallback, useMemo, useRef } from 'react';
import { Link, Outlet, useLocation, useNavigate } from 'react-router-dom';
import api from '../../api/client';
import { useTheme } from '../../context/ThemeContext';
import { useLanguage } from '../../context/LanguageContext';
import styles from './AppShell.module.css';

export function getModelOptions(t) {
  return [
    { label: t('autoSelectModel'), value: '', groupKey: 'groupAuto' },
    { label: 'Claude Sonnet 5', value: 'anthropic/claude-sonnet-5', groupKey: 'groupPowerful' },
    { label: 'Claude Opus 5', value: 'anthropic/claude-opus-5', groupKey: 'groupPowerful' },
    { label: 'Claude Sonnet 4.6', value: 'anthropic/claude-sonnet-4-6', groupKey: 'groupPowerful' },
    { label: 'Claude Opus 4.7', value: 'anthropic/claude-opus-4-7', groupKey: 'groupPowerful' },
    { label: 'Gemini 3.6 Flash', value: 'gemini/gemini-3.6-flash', groupKey: 'groupPowerful' },
    { label: 'GPT-4o', value: 'openai/gpt-4o', groupKey: 'groupPowerful' },
    { label: 'Llama 3.1 405B', value: 'groq/llama-3.1-405b-reasoning', groupKey: 'groupPowerful' },
    { label: 'DeepSeek Reasoner', value: 'deepseek/deepseek-reasoner', groupKey: 'groupBalanced' },
    { label: 'DeepSeek Chat', value: 'deepseek/deepseek-chat', groupKey: 'groupBalanced' },
    { label: 'Claude Haiku 4.5', value: 'anthropic/claude-haiku-4-5-20251001', groupKey: 'groupBalanced' },
    { label: 'Gemini 3.5 Flash', value: 'gemini/gemini-3.5-flash', groupKey: 'groupFast' },
    { label: 'Gemini 3.5 Flash Lite', value: 'gemini/gemini-3.5-flash-lite', groupKey: 'groupFast' },
    { label: 'GPT-4o Mini', value: 'openai/gpt-4o-mini', groupKey: 'groupFast' },
    { label: 'Llama 3.3 70B', value: 'groq/llama-3.3-70b-versatile', groupKey: 'groupFast' },
  ];
}

function getSessionUUID() {
  const KEY = 'vexorph.session_uuid';
  let u = localStorage.getItem(KEY);
  if (!u) {
    u = 'sess-' + Math.random().toString(36).slice(2, 10) + Date.now().toString(36);
    localStorage.setItem(KEY, u);
  }
  return u;
}

export default function AppShell() {
  const location = useLocation();
  const navigate = useNavigate();
  const { theme, toggleTheme } = useTheme();
  const { lang, toggleLanguage, t } = useLanguage();

  const sessionUUID = useMemo(() => getSessionUUID(), []);

  // Responsive sidebar collapse state
  const [sidebarOpen, setSidebarOpen] = useState(() => {
    if (typeof window !== 'undefined' && window.innerWidth < 768) return false;
    const stored = localStorage.getItem('vexorph.sidebarOpen');
    return stored ? stored === 'true' : true;
  });

  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  // Global Chat & Preference States
  const [chats, setChats] = useState([]);
  const [activeChatId, setActiveChatId] = useState(null);
  const [selectedModel, setSelectedModel] = useState(() => localStorage.getItem('vexorph.selectedModel') || '');
  const [routerLogic, setRouterLogic] = useState(() => localStorage.getItem('vexorph.routerLogic') || 'cost_optimized');
  const [search, setSearch] = useState('');
  const [saveStatus, setSaveStatus] = useState('idle');

  // Custom Model Dropdown State
  const [modelDropdownOpen, setModelDropdownOpen] = useState(false);
  const modelDropdownRef = useRef(null);

  useEffect(() => {
    const handleClickOutside = (e) => {
      if (modelDropdownRef.current && !modelDropdownRef.current.contains(e.target)) {
        setModelDropdownOpen(false);
      }
    };
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  // Persist sidebar state
  useEffect(() => {
    localStorage.setItem('vexorph.sidebarOpen', String(sidebarOpen));
  }, [sidebarOpen]);

  // Persist model & router preferences
  useEffect(() => {
    if (selectedModel) localStorage.setItem('vexorph.selectedModel', selectedModel);
    else localStorage.removeItem('vexorph.selectedModel');
  }, [selectedModel]);

  useEffect(() => {
    localStorage.setItem('vexorph.routerLogic', routerLogic);
  }, [routerLogic]);

  // Fetch chat list
  const loadChatList = useCallback(async () => {
    try {
      const res = await api.get('/chats', { params: { session_uuid: sessionUUID } });
      setChats(Array.isArray(res.data) ? res.data : []);
    } catch (err) {
      console.error('Sohbet listesi alınamadı:', err);
    }
  }, [sessionUUID]);

  useEffect(() => {
    loadChatList();
  }, [loadChatList]);

  // Create New Chat Handler
  const createNewChat = useCallback(async () => {
    try {
      const res = await api.post('/chats', {
        session_uuid: sessionUUID,
        selected_model: selectedModel || '',
        router_logic: routerLogic,
        messages: [],
      });
      const newChat = res.data;
      setActiveChatId(newChat.id);
      await loadChatList();
      if (location.pathname !== '/dashboard/chat') {
        navigate('/dashboard/chat');
      }
      if (window.innerWidth < 768) setMobileMenuOpen(false);
      return newChat;
    } catch (err) {
      console.error('Yeni sohbet oluşturulamadı:', err);
      setActiveChatId(null);
      if (location.pathname !== '/dashboard/chat') {
        navigate('/dashboard/chat');
      }
      return null;
    }
  }, [sessionUUID, selectedModel, routerLogic, loadChatList, location.pathname, navigate]);

  // Delete Chat Handler
  const deleteChat = useCallback(async (chatId, ev) => {
    ev?.stopPropagation();
    if (!confirm(t('deleteConfirm'))) return;
    try {
      await api.delete(`/chats/${chatId}`, { params: { session_uuid: sessionUUID } });
      if (activeChatId === chatId) {
        setActiveChatId(null);
      }
      await loadChatList();
    } catch (err) {
      console.error('Sohbet silinemedi:', err);
    }
  }, [activeChatId, sessionUUID, loadChatList, t]);

  // Pin Chat Handler
  const togglePin = useCallback(async (chat, ev) => {
    ev?.stopPropagation();
    try {
      await api.put(`/chats/${chat.id}`, { is_pinned: !chat.is_pinned }, { params: { session_uuid: sessionUUID } });
      await loadChatList();
    } catch (err) {
      console.error('Pin durumu değiştirilemedi:', err);
    }
  }, [sessionUUID, loadChatList]);

  // Select Chat Handler
  const selectChat = (chatId) => {
    setActiveChatId(chatId);
    if (location.pathname !== '/dashboard/chat') {
      navigate('/dashboard/chat');
    }
    if (window.innerWidth < 768) {
      setMobileMenuOpen(false);
    }
  };

  // Filtered Chats
  const filteredChats = useMemo(() => {
    const q = search.trim().toLowerCase();
    if (!q) return chats;
    return chats.filter(c =>
      (c.title || '').toLowerCase().includes(q) ||
      (c.summary || '').toLowerCase().includes(q)
    );
  }, [chats, search]);

  const modelOptions = useMemo(() => getModelOptions(t), [t]);
  const groupedModelOptions = useMemo(() => {
    const groups = {};
    modelOptions.forEach(o => {
      const groupLabel = t(o.groupKey);
      if (!groups[groupLabel]) groups[groupLabel] = [];
      groups[groupLabel].push(o);
    });
    return groups;
  }, [modelOptions, t]);

  const currentModelOption = useMemo(
    () => modelOptions.find(o => o.value === selectedModel) || modelOptions[0],
    [modelOptions, selectedModel]
  );

  const isMobile = typeof window !== 'undefined' && window.innerWidth < 768;

  return (
    <div className={styles.appContainer}>
      {/* Mobile Drawer Overlay */}
      {mobileMenuOpen && (
        <div className={styles.mobileOverlay} onClick={() => setMobileMenuOpen(false)} />
      )}

      {/* GEMINI SIDEBAR */}
      <aside className={`
        ${styles.sidebar}
        ${sidebarOpen ? styles.sidebarExpanded : styles.sidebarCollapsed}
        ${isMobile && !mobileMenuOpen ? styles.sidebarHiddenMobile : ''}
      `}>
        {/* Top Header inside Sidebar */}
        <div className={styles.sidebarHeader}>
          <button
            className={styles.toggleBtn}
            onClick={() => {
              if (isMobile) setMobileMenuOpen(false);
              else setSidebarOpen(prev => !prev);
            }}
            title={sidebarOpen ? t('collapseMenu') : t('expandMenu')}
          >
            <span className="material-symbols-outlined">
              {sidebarOpen ? 'menu_open' : 'menu'}
            </span>
          </button>

          {sidebarOpen && (
            <Link to="/" className={styles.brandWrap}>
              <img src="/logo_icon.png" alt="Vexorph Logo" className={styles.logoImg} />
              <span className={styles.brandName}>{t('brand')}</span>
            </Link>
          )}
        </div>

        {/* Action: New Chat Button */}
        <div className={styles.newChatAction}>
          <button
            className={`${styles.newChatBtn} ${!sidebarOpen ? styles.newChatBtnCollapsed : ''}`}
            onClick={createNewChat}
            title={t('newChat')}
          >
            <span className={`material-symbols-outlined ${styles.newChatIcon}`}>add</span>
            {sidebarOpen && <span>{t('newChat')}</span>}
          </button>
        </div>

        {/* Search input in sidebar (expanded mode) */}
        {sidebarOpen && chats.length > 0 && (
          <div className={styles.searchSection}>
            <div className={styles.searchInputWrap}>
              <span className="material-symbols-outlined" style={{ fontSize: 16 }}>search</span>
              <input
                type="text"
                className={styles.searchInput}
                placeholder={t('searchPlaceholder')}
                value={search}
                onChange={e => setSearch(e.target.value)}
              />
            </div>
          </div>
        )}

        {/* Navigation & Chat History List */}
        <div className={styles.sidebarNav}>
          {/* Core Modules */}
          {sidebarOpen && <div className={styles.navSectionTitle}>{t('navSection')}</div>}
          <Link
            to="/dashboard/chat"
            className={`${styles.navItem} ${location.pathname === '/dashboard/chat' ? styles.navItemActive : ''}`}
            title={t('navChat')}
          >
            <span className={`material-symbols-outlined ${styles.navIcon}`}>forum</span>
            {sidebarOpen && <span>{t('navChat')}</span>}
          </Link>

          <Link
            to="/dashboard/cluster"
            className={`${styles.navItem} ${location.pathname === '/dashboard/cluster' ? styles.navItemActive : ''}`}
            title={t('navCluster')}
          >
            <span className={`material-symbols-outlined ${styles.navIcon}`}>hub</span>
            {sidebarOpen && <span>{t('navCluster')}</span>}
          </Link>

          <Link
            to="/dashboard/team"
            className={`${styles.navItem} ${location.pathname === '/dashboard/team' ? styles.navItemActive : ''}`}
            title={t('navTeam')}
          >
            <span className={`material-symbols-outlined ${styles.navIcon}`}>groups</span>
            {sidebarOpen && <span>{t('navTeam')}</span>}
          </Link>

          {/* Recent Chat History */}
          {sidebarOpen && (
            <>
              <div className={styles.navSectionTitle} style={{ marginTop: 12 }}>
                {t('recentChatsSection')}
              </div>
              {filteredChats.length === 0 ? (
                <div style={{ padding: '8px 12px', fontSize: 12, color: 'var(--color-on-surface-muted)', opacity: 0.7 }}>
                  {search ? t('noChatsFound') : t('noChats')}
                </div>
              ) : (
                filteredChats.map(c => (
                  <div
                    key={c.id}
                    className={`
                      ${styles.chatHistoryItem}
                      ${activeChatId === c.id && location.pathname === '/dashboard/chat' ? styles.chatHistoryItemActive : ''}
                    `}
                    onClick={() => selectChat(c.id)}
                    title={c.summary || c.title}
                  >
                    <span className="material-symbols-outlined" style={{ fontSize: 16, flexShrink: 0 }}>
                      chat_bubble_outline
                    </span>
                    <span className={styles.chatTitleText}>
                      {c.title || t('untitledChat')}
                    </span>
                    <div className={styles.chatActions}>
                      <button
                        className={styles.actionBtn}
                        onClick={(e) => togglePin(c, e)}
                        title={c.is_pinned ? t('unpin') : t('pin')}
                      >
                        <span className={`material-symbols-outlined ${styles.pinnedIcon}`}>
                          {c.is_pinned ? 'push_pin' : 'push_pin'}
                        </span>
                      </button>
                      <button
                        className={`${styles.actionBtn} ${styles.actionBtnDanger}`}
                        onClick={(e) => deleteChat(c.id, e)}
                        title={t('delete')}
                      >
                        <span className="material-symbols-outlined" style={{ fontSize: 14 }}>delete</span>
                      </button>
                    </div>
                  </div>
                ))
              )}
            </>
          )}
        </div>

        {/* Sidebar Footer */}
        <div className={styles.sidebarFooter}>
          <Link
            to="/dashboard/settings"
            className={`${styles.navItem} ${location.pathname === '/dashboard/settings' ? styles.navItemActive : ''}`}
            title={t('navSettings')}
          >
            <span className={`material-symbols-outlined ${styles.navIcon}`}>settings</span>
            {sidebarOpen && <span>{t('navSettings')}</span>}
          </Link>


          {/* Language Toggle Button */}
          <button
            onClick={toggleLanguage}
            className={styles.navItem}
            style={{ border: 'none', background: 'transparent', textAlign: 'left', cursor: 'pointer', width: '100%' }}
            title={lang === 'tr' ? 'Switch to English' : 'Türkçeye geç'}
          >
            <span className={`material-symbols-outlined ${styles.navIcon}`}>translate</span>
            {sidebarOpen && <span>{lang === 'tr' ? 'English (EN)' : 'Türkçe (TR)'}</span>}
          </button>

        </div>
      </aside>

      {/* MAIN CONTAINER */}
      <div className={styles.mainContainer}>
        {/* GEMINI TOP HEADER */}
        <header className={styles.geminiHeader}>
          <div className={styles.headerLeft}>
            {/* Mobile menu trigger */}
            {isMobile && (
              <button
                className={styles.toggleBtn}
                onClick={() => setMobileMenuOpen(true)}
                title={t('openMenu')}
              >
                <span className="material-symbols-outlined">menu</span>
              </button>
            )}

            {/* Custom Model Selection Dropdown */}
            <div className={styles.modelSelectorWrap} ref={modelDropdownRef}>
              <button
                type="button"
                className={`${styles.customDropdownBtn} ${modelDropdownOpen ? styles.customDropdownBtnActive : ''}`}
                onClick={() => setModelDropdownOpen(prev => !prev)}
              >
                <span className={styles.modelLabelText}>{currentModelOption.label}</span>
                <span className={`material-symbols-outlined ${styles.selectArrow} ${modelDropdownOpen ? styles.arrowRotated : ''}`}>
                  expand_more
                </span>
              </button>

              {modelDropdownOpen && (
                <div className={styles.customDropdownMenu}>
                  {Object.entries(groupedModelOptions).map(([groupLabel, opts]) => (
                    <div key={groupLabel} className={styles.dropdownGroup}>
                      <div className={styles.dropdownGroupHeader}>{groupLabel}</div>
                      {opts.map(o => (
                        <div
                          key={o.value}
                          className={`${styles.dropdownItem} ${selectedModel === o.value ? styles.dropdownItemActive : ''}`}
                          onClick={() => {
                            setSelectedModel(o.value);
                            setModelDropdownOpen(false);
                          }}
                        >
                          <span className={styles.dropdownItemLabel}>{o.label}</span>
                          {selectedModel === o.value && (
                            <span className="material-symbols-outlined" style={{ fontSize: 16, color: '#2660ff' }}>check</span>
                          )}
                        </div>
                      ))}
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>

          {/* Router Logic Pills */}
          <div className={styles.headerCenter}>
            <button
              className={`${styles.routerChip} ${routerLogic === 'cost_optimized' ? styles.routerChipActive : ''}`}
              onClick={() => setRouterLogic('cost_optimized')}
              title={t('routerFastTooltip')}
            >
              {t('routerFast')}
            </button>
            <button
              className={`${styles.routerChip} ${routerLogic === 'balanced' ? styles.routerChipActive : ''}`}
              onClick={() => setRouterLogic('balanced')}
              title={t('routerBalancedTooltip')}
            >
              {t('routerBalanced')}
            </button>
            <button
              className={`${styles.routerChip} ${routerLogic === 'quality_optimized' ? styles.routerChipActive : ''}`}
              onClick={() => setRouterLogic('quality_optimized')}
              title={t('routerQualityTooltip')}
            >
              {t('routerQuality')}
            </button>
          </div>

          {/* Right Status */}
          <div className={styles.headerRight}>
            {saveStatus === 'saved' && (
              <span className={styles.saveBadge}>
                <span className="material-symbols-outlined" style={{ fontSize: 14 }}>cloud_done</span>
                {t('statusSaved')}
              </span>
            )}
            {saveStatus === 'saving' && (
              <span className={styles.saveBadge} style={{ color: 'var(--color-warning)', borderColor: 'rgba(245,158,11,0.2)' }}>
                <span className="material-symbols-outlined anim-spin" style={{ fontSize: 14 }}>sync</span>
                {t('statusSaving')}
              </span>
            )}
          </div>
        </header>

        {/* Page Content Outlet */}
        <main className={styles.mainBody}>
          <Outlet context={{
            sessionUUID,
            chats,
            activeChatId,
            setActiveChatId,
            selectedModel,
            setSelectedModel,
            routerLogic,
            setRouterLogic,
            createNewChat,
            deleteChat,
            togglePin,
            loadChatList,
            setSaveStatus,
            sidebarOpen,
            setSidebarOpen,
            lang,
            toggleLanguage,
            t,
          }} />
        </main>
      </div>
    </div>
  );
}
