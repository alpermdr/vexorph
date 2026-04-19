import React, { useState, useRef, useEffect } from 'react';
import { useAuth } from '../context/AuthContext';
import api from '../api/client';
import MarkdownRenderer from '../components/ui/MarkdownRenderer';
import StatusChip from '../components/ui/StatusChip';
import styles from './ChatPage.module.css';

const DEFAULT_SYSTEM_PROMPT = "You are a helpful AI assistant orchestrated by Vexorph.";

export default function ChatPage() {
  const { userKey } = useAuth();
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [routerLogic, setRouterLogic] = useState('cost_optimized');
  
  const bottomRef = useRef(null);
  const inputRef = useRef(null);

  // Auto-scroll to bottom
  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, loading]);

  const handleSubmit = async (e) => {
    e?.preventDefault();
    if (!input.trim() || loading) return;

    const userText = input.trim();
    setInput('');
    
    const newMsgs = [...messages, { role: 'user', content: userText }];
    setMessages(newMsgs);
    setLoading(true);

    try {
      const payload = {
        messages: [
          { role: 'system', content: DEFAULT_SYSTEM_PROMPT },
          ...newMsgs.map(m => ({ role: m.role, content: m.content }))
        ],
        key: userKey,
        router_logic: routerLogic
      };

      const res = await api.post('/process', payload);
      
      setMessages(prev => [
        ...prev,
        {
          role: 'assistant',
          content: res.data.response,
          metadata: {
            provider: res.data.provider,
            model: res.data.model,
            cost: res.data.cost,
            time: res.data.process_time_ms
          }
        }
      ]);
    } catch (err) {
      console.error(err);
      setMessages(prev => [
        ...prev,
        {
          role: 'assistant',
          content: '⚠️ System Error: Unable to reach the orchestrator. Please check your connection or system key budget.',
          isError: true
        }
      ]);
    } finally {
      setLoading(false);
      // Focus input back
      setTimeout(() => inputRef.current?.focus(), 10);
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSubmit();
    }
  };

  return (
    <div className={styles.root}>
      {/* ── Header ── */}
      <header className={styles.header}>
        <div className={styles.headerLeft}>
          <h1 className={styles.title}>Orchestrator Terminal</h1>
          <StatusChip label="NODE ACTIVE" status="online" />
        </div>
        
        <div className={styles.headerRight}>
          <select 
            value={routerLogic} 
            onChange={e => setRouterLogic(e.target.value)}
            className={styles.routerSelect}
          >
            <option value="cost_optimized">Cost Optimized</option>
            <option value="speed_optimized">Speed Optimized</option>
            <option value="accuracy_optimized">Accuracy Optimized</option>
          </select>
        </div>
      </header>

      {/* ── Chat Feed ── */}
      <div className={styles.feed}>
        {messages.length === 0 ? (
          <div className={styles.emptyState}>
            <span className="material-symbols-outlined" style={{ fontSize: 48, color: 'var(--color-outline-variant)' }}>
              forum
            </span>
            <h2>Awaiting Input</h2>
            <p>Enter a prompt below to initialize connection.</p>
          </div>
        ) : (
          <div className={styles.messagesWrap}>
            {messages.map((msg, i) => (
              <div key={i} className={`${styles.message} ${styles[msg.role]} ${msg.isError ? styles.errorMsg : ''}`}>
                <div className={styles.avatar}>
                  {msg.role === 'user' ? 'U' : <span className="material-symbols-outlined">smart_toy</span>}
                </div>
                <div className={styles.contentWrap}>
                  <div className={styles.bubble}>
                    {msg.role === 'user' ? (
                      <div className={styles.rawText}>{msg.content}</div>
                    ) : (
                      <MarkdownRenderer content={msg.content} />
                    )}
                  </div>
                  
                  {/* Metadata pill for assistant */}
                  {msg.metadata && (
                    <div className={styles.metadataPill}>
                      <span>{msg.metadata.provider}/{msg.metadata.model}</span>
                      <span className={styles.metaSep}>•</span>
                      <span>{msg.metadata.time?.toFixed(0)}ms</span>
                      <span className={styles.metaSep}>•</span>
                      <span style={{ color: 'var(--color-success)' }}>${msg.metadata.cost?.toFixed(5)}</span>
                    </div>
                  )}
                </div>
              </div>
            ))}
            
            {loading && (
              <div className={`${styles.message} ${styles.assistant}`}>
                <div className={styles.avatar}>
                  <span className="material-symbols-outlined anim-spin">autorenew</span>
                </div>
                <div className={styles.bubble}>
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

      {/* ── Input Area ── */}
      <div className={styles.inputArea}>
        <div className={styles.inputContainer}>
          <textarea
            ref={inputRef}
            className={styles.textarea}
            value={input}
            onChange={e => setInput(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="Type your prompt here... (Shift+Enter for newline)"
            rows={1}
            disabled={loading}
          />
          <button 
            className={styles.sendBtn} 
            onClick={handleSubmit}
            disabled={!input.trim() || loading}
          >
            <span className="material-symbols-outlined">send</span>
          </button>
        </div>
        <div className={styles.inputHint}>
          Routing logic: <strong>{routerLogic.replace('_', ' ')}</strong>
        </div>
      </div>
    </div>
  );
}
