import React, { useState } from 'react';
import { useOutletContext } from 'react-router-dom';
import api from '../api/client';
import MarkdownRenderer from '../components/ui/MarkdownRenderer';
import CustomSelect from '../components/ui/CustomSelect';

const MODEL_OPTIONS = [
  { label: 'Otomatik (Router Seçimi)', value: '' },
  { label: 'Claude Opus 5.5', value: 'anthropic/claude-opus-5-5' },
  { label: 'Claude Sonnet 5.5', value: 'anthropic/claude-sonnet-5-5' },
  { label: 'Gemini 4 Neon', value: 'gemini/gemini-4-neon' },
  { label: 'GPT-6.2 Sol', value: 'openai/gpt-6.2-sol' },
  { label: 'Qwen 3.8 27B', value: 'groq/qwen3.8-27b' },
  { label: 'DeepSeek V4 Pro', value: 'deepseek/deepseek-v4-pro' },
  { label: 'DeepSeek V4.1 Flash', value: 'deepseek/deepseek-flash' },
  { label: 'Claude Haiku 5.5', value: 'anthropic/claude-haiku-5-5' },
  { label: 'Gemini 3.8 Flash', value: 'gemini/gemini-3.8-flash' },
  { label: 'Gemini 3.5 Flash Lite', value: 'gemini/gemini-3.5-flash-lite' },
  { label: 'GPT-6 Luna', value: 'openai/gpt-6-luna' },
  { label: 'Muse Spark Open', value: 'groq/meta-models/muse-spark-open' },
];

const fieldStyle = {
  width: '100%',
  padding: '12px 14px',
  borderRadius: 12,
  border: '1px solid var(--color-outline-variant)',
  background: 'var(--color-surface-low)',
  color: 'var(--color-on-surface)',
};

const cardStyle = {
  background: 'var(--color-surface)',
  border: '1px solid var(--color-outline-variant)',
  borderRadius: 'var(--radius-xl)',
  padding: 24,
};

function buildPayload(goal, process, model) {
  const pinnedModel = model?.trim() || undefined;

  return {
    process,
    agents: [
      {
        role: 'Planner',
        goal: `Net bir strateji cikar: ${goal}`,
        backstory: 'Kapsami netlestirir ve uygulanabilir bir yol haritasi olusturur.',
        model: pinnedModel,
      },
      {
        role: 'Builder',
        goal: `Ana cozum icerigini uret: ${goal}`,
        backstory: 'Sorunu cozer ve uygulanabilir ana cevabi olusturur.',
        model: pinnedModel,
      },
      {
        role: 'Reviewer',
        goal: `Sonucu gozden gecir ve iyilestir: ${goal}`,
        backstory: 'Ciktiyi kontrol eder, eksikleri bulur ve netlestirir.',
        model: pinnedModel,
      },
    ],
    tasks: [
      {
        description: `Su hedef icin kisa bir uygulama plani cikar: ${goal}`,
        expected_output: 'Kisa, net ve uygulanabilir bir plan',
        agent_index: 0,
      },
      {
        description: `Su hedef icin asil cozum icerigini uret: ${goal}`,
        expected_output: 'Uygulanabilir ana cozum',
        agent_index: 1,
      },
      {
        description: `Olusan sonucu incele, cilala ve son halini ver: ${goal}`,
        expected_output: 'Iyilestirilmis final cikti',
        agent_index: 2,
      },
    ],
  };
}

export default function TeamPage() {
  const { sessionUUID, loadChatList } = useOutletContext() || {};
  const [goal, setGoal] = useState('');
  const [process, setProcess] = useState('sequential');
  const [model, setModel] = useState('');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');

  const handleRun = async (e) => {
    e.preventDefault();
    if (!goal.trim() || loading) return;

    setLoading(true);
    setError('');

    try {
      const payload = buildPayload(goal.trim(), process, model);
      if (sessionUUID) payload.session_uuid = sessionUUID;
      const { data } = await api.post('/team/run', payload);
      setResult(data);
      if (loadChatList) loadChatList();
    } catch (err) {
      setError(err?.response?.data?.detail || err.message || 'Team calistirilamadi.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ maxWidth: 1400, width: '100%', margin: '0 auto', padding: '32px 36px 48px', display: 'grid', gap: 24, boxSizing: 'border-box' }}>
      <div style={cardStyle}>
        <h1 style={{ margin: 0, fontFamily: 'var(--font-headline)' }}>Team</h1>
        <p style={{ margin: '10px 0 0', color: 'var(--color-on-surface-muted)', lineHeight: 1.6 }}>
          Team modu artik bos degil. Tek bir hedef verin; planlayici, uretici ve gozden gecirici ekip halinde calissin.
        </p>
      </div>

      <form onSubmit={handleRun} style={{ ...cardStyle, display: 'grid', gap: 16 }}>
        <div style={{ display: 'grid', gap: 8 }}>
          <label htmlFor="team-goal" style={{ fontSize: 14, fontWeight: 600, color: 'var(--color-on-surface)' }}>
            Ekip Hedefi
          </label>
          <textarea
            id="team-goal"
            value={goal}
            onChange={(e) => setGoal(e.target.value)}
            rows={5}
            placeholder="Örnek: Yeni bir SaaS ana sayfası için değer önerisi, içerik yapısı ve çıkış planı hazırla."
            style={{
              ...fieldStyle,
              resize: 'vertical',
              outline: 'none',
              transition: 'border-color 0.2s ease, box-shadow 0.2s ease',
              fontFamily: 'inherit',
              lineHeight: '1.5'
            }}
            onFocus={(e) => {
              e.target.style.borderColor = 'var(--color-primary)';
              e.target.style.boxShadow = '0 0 0 3px rgba(38, 96, 255, 0.15)';
            }}
            onBlur={(e) => {
              e.target.style.borderColor = 'var(--color-outline-variant)';
              e.target.style.boxShadow = 'none';
            }}
          />
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))', gap: 16 }}>
          <div style={{ display: 'grid', gap: 8 }}>
            <label style={{ fontSize: 14, fontWeight: 600, color: 'var(--color-on-surface)' }}>Süreç</label>
            <div style={{
              display: 'flex',
              gap: 4,
              background: 'var(--color-surface-low)',
              padding: 4,
              borderRadius: 14,
              border: '1px solid var(--color-outline-variant)'
            }}>
              <button
                type="button"
                onClick={() => setProcess('sequential')}
                style={{
                  flex: 1,
                  padding: '10px 14px',
                  borderRadius: 10,
                  border: 'none',
                  background: process === 'sequential' ? 'var(--color-primary)' : 'transparent',
                  color: process === 'sequential' ? '#ffffff' : 'var(--color-on-surface-muted)',
                  fontWeight: 600,
                  fontSize: 13,
                  cursor: 'pointer',
                  transition: 'all 0.2s ease',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  gap: 6
                }}
              >
                <span className="material-symbols-outlined" style={{ fontSize: 16 }}>format_list_numbered</span>
                Sequential
              </button>
              <button
                type="button"
                onClick={() => setProcess('parallel')}
                style={{
                  flex: 1,
                  padding: '10px 14px',
                  borderRadius: 10,
                  border: 'none',
                  background: process === 'parallel' ? 'var(--color-primary)' : 'transparent',
                  color: process === 'parallel' ? '#ffffff' : 'var(--color-on-surface-muted)',
                  fontWeight: 600,
                  fontSize: 13,
                  cursor: 'pointer',
                  transition: 'all 0.2s ease',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  gap: 6
                }}
              >
                <span className="material-symbols-outlined" style={{ fontSize: 16 }}>alt_route</span>
                Parallel
              </button>
            </div>
          </div>

          <div style={{ display: 'grid', gap: 8 }}>
            <label htmlFor="team-model" style={{ fontSize: 14, fontWeight: 600, color: 'var(--color-on-surface)' }}>
              Model (Opsiyonel)
            </label>
            <CustomSelect
              value={model}
              onChange={(val) => setModel(val)}
              options={MODEL_OPTIONS}
              placeholder="Otomatik (Akıllı Router)"
            />
          </div>
        </div>

        <div style={{ display: 'flex', gap: 12, flexWrap: 'wrap' }}>
          <button
            type="submit"
            disabled={loading || !goal.trim()}
            style={{
              padding: '12px 24px',
              borderRadius: 12,
              border: 'none',
              background: 'var(--color-primary)',
              color: '#fff',
              fontWeight: 700,
              fontSize: 14,
              cursor: loading || !goal.trim() ? 'not-allowed' : 'pointer',
              opacity: loading || !goal.trim() ? 0.6 : 1,
              transition: 'all 0.2s ease'
            }}
          >
            {loading ? 'Çalışıyor...' : 'Team Çalıştır'}
          </button>
        </div>
      </form>

      {error && (
        <div style={{ ...cardStyle, borderColor: 'rgba(255,180,171,0.35)', color: 'var(--color-error)' }}>
          {error}
        </div>
      )}

      {result && (
        <>
          <div style={cardStyle}>
            <h2 style={{ marginTop: 0, fontSize: 18 }}>Gorev Ciktilari</h2>
            <div style={{ display: 'grid', gap: 12 }}>
              {(result.tasks || []).map((task, index) => (
                <div
                  key={`${task.agent_role}-${index}`}
                  style={{
                    padding: 16,
                    borderRadius: 14,
                    background: 'var(--color-surface-low)',
                    border: '1px solid var(--color-outline-variant)',
                  }}
                >
                  <div style={{ fontWeight: 800 }}>{index + 1}. {task.agent_role}</div>
                  <div style={{ fontSize: 13, color: 'var(--color-on-surface-muted)', marginTop: 6 }}>
                    {task.model_used}
                  </div>
                  <div style={{ marginTop: 12 }}>
                    <MarkdownRenderer content={task.output || 'Cikti yok.'} />
                  </div>
                </div>
              ))}
            </div>
          </div>

          <div style={cardStyle}>
            <h2 style={{ marginTop: 0, fontSize: 18 }}>Final Cikti</h2>
            <MarkdownRenderer content={result.final_output || 'Final cikti yok.'} />
          </div>
        </>
      )}
    </div>
  );
}
