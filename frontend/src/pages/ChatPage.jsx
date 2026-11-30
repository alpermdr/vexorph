import React, { useState, useRef, useEffect, useMemo } from 'react';
import { useOutletContext, useNavigate } from 'react-router-dom';
import api, { streamQuery } from '../api/client';
import MarkdownRenderer from '../components/ui/MarkdownRenderer';
import { useLanguage } from '../context/LanguageContext';
import styles from './ChatPage.module.css';

const DEFAULT_SYSTEM_PROMPT = "You are a helpful AI assistant orchestrated by Vexorph.";

const LOGIC_TO_COST = {
  cost_optimized: 10,
  balanced: 50,
  quality_optimized: 100,
};

function debounce(fn, ms) {
  let timer = null;
  let lastArgs = null;

  function wrapped(...args) {
    const context = this;
    lastArgs = args;
    if (timer) clearTimeout(timer);
    timer = setTimeout(() => {
      timer = null;
      lastArgs = null;
      fn.apply(context, args);
    }, ms);
  }

  wrapped.cancel = () => {
    if (timer) clearTimeout(timer);
    timer = null;
    lastArgs = null;
  };

  wrapped.flush = () => {
    if (!timer) return Promise.resolve();
    const context = this;
    clearTimeout(timer);
    timer = null;
    const args = lastArgs;
    lastArgs = null;
    return Promise.resolve(args ? fn.apply(context, args) : undefined);
  };

  return wrapped;
}

export default function ChatPage() {
  const context = useOutletContext() || {};
  const {
    sessionUUID,
    activeChatId,
    setActiveChatId,
    selectedModel,
    setSelectedModel,
    routerLogic,
    setRouterLogic,
    loadChatList,
    setSaveStatus,
    t: outletT,
  } = context;

  const { t: hookT } = useLanguage();
  const t = outletT || hookT;
  const navigate = useNavigate();

  // --- Chat Messages State ---
  const [messages, setMessages] = useState([]);
  const [lastMeta, setLastMeta] = useState(null);
  const [loading, setLoading] = useState(false);
  const [input, setInput] = useState('');
  const [streamEnabled, setStreamEnabled] = useState(true);

  const bottomRef = useRef(null);
  const inputRef = useRef(null);

  // Auto-scroll (only when there are messages)
  useEffect(() => {
    if (messages.length > 0) {
      const t = setTimeout(() => bottomRef.current?.scrollIntoView({ behavior: 'smooth' }), 40);
      return () => clearTimeout(t);
    }
  }, [messages, loading, activeChatId]);

  // Auto-resize textarea upwards based on content
  useEffect(() => {
    if (inputRef.current) {
      inputRef.current.style.height = 'auto';
      inputRef.current.style.height = `${inputRef.current.scrollHeight}px`;
    }
  }, [input]);

  // Load messages when activeChatId changes
  useEffect(() => {
    let cancelled = false;
    async function loadChatMessages() {
      setMessages([]);
      setLastMeta(null);
      if (!activeChatId) return;
      try {
        const r = await api.get(`/chats/${activeChatId}`, { params: { session_uuid: sessionUUID } });
        if (cancelled) return;
        const msgs = (r.data?.messages || []).map(m => ({
          role: m.role,
          content: m.content || '',
          warnings: m.warnings || '',
          meta_model: m.meta_model || '',
          meta_router: m.meta_router || '',
          meta_from_cache: !!m.meta_from_cache,
          meta_usage: m.meta_usage || {},
          is_error: !!m.is_error,
        }));
        setMessages(msgs);
        if (r.data?.selected_model !== undefined && setSelectedModel) {
          setSelectedModel(r.data.selected_model || '');
        }
        if (r.data?.router_logic && setRouterLogic) {
          setRouterLogic(r.data.router_logic);
        }
      } catch (err) {
        if (err?.response?.status !== 403) {
          console.error('Sohbet mesajları yüklenemedi:', err);
        }
      }
    }
    loadChatMessages();
    return () => { cancelled = true; };
  }, [activeChatId, sessionUUID, setSelectedModel, setRouterLogic]);

  // Autosave debounced
  const autosave = useMemo(() => debounce(async (payload) => {
    if (!activeChatId || !setSaveStatus) return;
    setSaveStatus('saving');
    try {
      await api.put(`/chats/${activeChatId}`, payload, { params: { session_uuid: sessionUUID } });
      setSaveStatus('saved');
      setTimeout(() => setSaveStatus(s => s === 'saved' ? 'idle' : s), 1500);
      if (loadChatList) await loadChatList();
    } catch (err) {
      console.error('Sohbet otomatik kaydetme hatası:', err);
      setSaveStatus('error');
      setTimeout(() => setSaveStatus(s => s === 'error' ? 'idle' : s), 2500);
    }
  }, 800), [activeChatId, sessionUUID, setSaveStatus, loadChatList]);

  useEffect(() => {
    if (!activeChatId) return;
    if (messages.length === 0 && !selectedModel) return;
    autosave({
      messages: messages.map((m, i) => ({
        role: m.role,
        content: m.content || '',
        warnings: m.warnings || '',
        meta_model: m.meta_model || '',
        meta_router: m.meta_router || '',
        meta_from_cache: !!m.meta_from_cache,
        meta_usage: m.meta_usage || {},
        is_error: !!m.is_error,
        order_index: i,
      })),
      selected_model: selectedModel || '',
      router_logic: routerLogic,
    });
  }, [messages, selectedModel, routerLogic, activeChatId, autosave]);

  useEffect(() => () => autosave.flush(), [autosave]);

  // Submit Message
  const sendMessageText = async (textToSend) => {
    const userText = (textToSend || input).trim();
    if (!userText || loading) return;

    setInput('');

    let chatId = activeChatId;
    if (!chatId) {
      if (setSaveStatus) setSaveStatus('saving');
      try {
        const r = await api.post('/chats', {
          session_uuid: sessionUUID,
          selected_model: selectedModel || '',
          router_logic: routerLogic,
          messages: [{ role: 'user', content: userText, order_index: 0 }],
        });
        chatId = r.data.id;
        if (setActiveChatId) setActiveChatId(chatId);
        if (setSaveStatus) setSaveStatus('saved');
        if (loadChatList) await loadChatList();
      } catch (err) {
        console.error('Yeni sohbet oluşturma hatası:', err);
      }
    }

    const userMsg = { role: 'user', content: userText };
    const newMsgs = [...messages, userMsg];
    setMessages(newMsgs);
    setLoading(true);
    setLastMeta(null);

    try {
      const payload = {
        messages: [
          { role: 'system', content: DEFAULT_SYSTEM_PROMPT },
          ...newMsgs.map(m => ({ role: m.role, content: m.content }))
        ],
        cost_preference: LOGIC_TO_COST[routerLogic] ?? 50,
        respondent_model: selectedModel || null,
        stream: streamEnabled,
        session_uuid: chatId,
      };

      if (streamEnabled) {
        const assistantIndex = newMsgs.length;
        setMessages(prev => [...prev, {
          role: 'assistant',
          content: '',
          warnings: '',
          meta_model: '',
          meta_router: '',
          meta_from_cache: false,
          meta_usage: {},
          is_error: false,
        }]);

        const data = await streamQuery(payload, (delta) => {
          setMessages(prev => prev.map((m, i) => (
            i === assistantIndex ? { ...m, content: (m.content || '') + delta } : m
          )));
        });

        setMessages(prev => prev.map((m, i) => (
          i === assistantIndex ? {
            ...m,
            content: data.output || (m.content?.trim() ? m.content : '(No response)'),
            warnings: data.warnings || '',
            meta_model: data.selected_model || '',
            meta_router: data.router_used || '',
            meta_from_cache: !!data.from_cache,
            meta_usage: data.usage || {},
          } : m
        )));
        setLastMeta({
          model: data.selected_model,
          router: data.router_used,
          fromCache: data.from_cache,
        });
      } else {
        const res = await api.post('/query', payload);
        const data = res.data || {};
        const assistantMsg = {
          role: 'assistant',
          content: data.output || '(No response)',
          warnings: data.warnings || '',
          meta_model: data.selected_model || '',
          meta_router: data.router_used || '',
          meta_from_cache: !!data.from_cache,
          meta_usage: data.usage || {},
          is_error: false,
        };
        setMessages(prev => [...prev, assistantMsg]);
        setLastMeta({
          model: data.selected_model,
          router: data.router_used,
          fromCache: data.from_cache,
        });
      }
      if (loadChatList) await loadChatList();
    } catch (err) {
      let rawMsg = err?.response?.data?.detail || err.message || 'Error occurred';
      let displayMsg = rawMsg;

      const lower = String(rawMsg).toLowerCase();
      if (
        (lower.includes('missing') && lower.includes('api key')) ||
        lower.includes('api key') ||
        lower.includes('apikey') ||
        lower.includes('api_key')
      ) {
        displayMsg = 'Lütfen Ayarlar sayfasından API Key girin.';
      }

      console.error(err);
      setMessages(prev => [...prev, {
        role: 'assistant',
        content: displayMsg.startsWith('⚠️') ? displayMsg : `⚠️ ${displayMsg}`,
        is_error: true,
      }]);
    } finally {
      setLoading(false);
      setTimeout(() => inputRef.current?.focus(), 50);
    }
  };

  const handleSubmit = (e) => {
    e?.preventDefault();
    sendMessageText(input);
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSubmit();
    }
  };

  return (
    <div className={styles.root}>
      <div className={`${styles.feed} ${messages.length === 0 ? styles.welcomeFeed : ''}`}>
        {messages.length === 0 ? (
          /* Gemini Welcome Screen */
          <div className={styles.welcomeContainer}>
            <div className={styles.welcomeHeader}>
              <div className={styles.welcomeGreeting}>
                <span className={`material-symbols-outlined ${styles.sparkleIcon}`}>auto_awesome</span>
                <h1 className={styles.welcomeTitle}>{t('welcomeTitle')}</h1>
              </div>
              <p className={styles.welcomeSubtitle}>
                {t('welcomeSubtitle')}
              </p>
            </div>
          </div>
        ) : (
          /* Chat Messages Feed */
          <div className={styles.messagesWrap}>
            {messages.map((msg, i) => (
              <div key={i} className={`${styles.message} ${styles[msg.role]} ${msg.is_error ? styles.errorMsg : ''}`}>
                <div className={styles.avatar}>
                  {msg.role === 'user'
                    ? <span className="material-symbols-outlined" style={{ fontSize: 20 }}>person</span>
                    : <img src="/logo_icon.png" alt="Vexorph" style={{ width: 18, height: 18, objectFit: 'contain' }} />
                  }
                </div>
                <div className={styles.contentWrap}>
                  <div className={styles.bubble}>
                    {msg.role === 'user' ? (
                      <div className={styles.rawText}>{msg.content}</div>
                    ) : (
                      <>
                        <MarkdownRenderer content={msg.content} />
                        {msg.warnings && (
                          <pre style={{
                            marginTop: 12, padding: 10, borderRadius: 8,
                            background: 'rgba(245,158,11,0.08)', color: 'var(--color-warning)',
                            fontSize: 11, fontFamily: 'var(--font-mono)', whiteSpace: 'pre-wrap',
                            border: '1px solid rgba(245,158,11,0.2)'
                          }}>{msg.warnings}</pre>
                        )}
                      </>
                    )}
                  </div>

                  {/* Metadata Pill */}
                  {msg.meta_model && (
                    <div className={styles.metaBadges}>
                      <span className={styles.metaBadge}>
                        MODEL: {msg.meta_model.split('/').pop()}
                      </span>
                      {msg.meta_router && (
                        <span className={styles.metaBadge}>
                          ROUTER: {msg.meta_router}
                        </span>
                      )}
                      {msg.meta_from_cache && (
                        <span className={styles.metaBadge} style={{ color: 'var(--color-success)' }}>
                          CACHED
                        </span>
                      )}
                    </div>
                  )}
                </div>
              </div>
            ))}

            {loading && (
              <div className={`${styles.message} ${styles.assistant}`}>
                <div className={styles.avatar}>V</div>
                <div className={styles.bubble} style={{ display: 'flex', alignItems: 'center', minHeight: 44 }}>
                  <span className={styles.typingDot} />
                  <span className={styles.typingDot} />
                  <span className={styles.typingDot} />
                </div>
              </div>
            )}

            <div ref={bottomRef} />
          </div>
        )}
      </div>

      {/* Floating Gemini Input Capsule */}
      <div className={styles.inputArea}>
        <div className={styles.inputCapsule}>
          <textarea
            ref={inputRef}
            className={styles.textarea}
            value={input}
            onChange={e => setInput(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder={t('inputPlaceholder')}
            rows={1}
            disabled={loading}
          />
          <button
            className={styles.sendBtn}
            onClick={handleSubmit}
            disabled={!input.trim() || loading}
            title={t('sendTitle')}
          >
            <span className="material-symbols-outlined">send</span>
          </button>
        </div>
        <div className={styles.inputFooter}>
          <span>{t('inputFooter')}</span>
          <label style={{ display: 'inline-flex', alignItems: 'center', gap: 6, cursor: 'pointer' }}>
            <input
              type="checkbox"
              checked={streamEnabled}
              onChange={e => setStreamEnabled(e.target.checked)}
              disabled={loading}
            />
            Streaming
          </label>
        </div>
      </div>
    </div>
  );
}
