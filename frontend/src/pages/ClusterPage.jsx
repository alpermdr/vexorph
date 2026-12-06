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

export default function ClusterPage() {
  const { sessionUUID, loadChatList } = useOutletContext() || {};
  const [project, setProject] = useState('Vexorph');
  const [goal, setGoal] = useState('');
  const [parsingModel, setParsingModel] = useState('');
  const [agentModel, setAgentModel] = useState('');
  const [presentationModel, setPresentationModel] = useState('');
  const [globalRole, setGlobalRole] = useState('');
  const [images, setImages] = useState([]);
  const [useCache, setUseCache] = useState(true);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');

  const handleImages = async (e) => {
    const files = Array.from(e.target.files || []);
    const parts = await Promise.all(files.map((file) => new Promise((resolve) => {
      const reader = new FileReader();
      reader.onload = () => resolve({ data: reader.result, mimeType: file.type || 'image/png' });
      reader.onerror = () => resolve(null);
      reader.readAsDataURL(file);
    })));
    setImages(parts.filter(Boolean));
  };

  const handleRun = async (e) => {
    e.preventDefault();
    if (!goal.trim() || loading) return;

    setLoading(true);
    setError('');

    try {
      const { data } = await api.post('/cluster/run', {
        project: project.trim() || 'Vexorph',
        goal: goal.trim(),
        parsing_model: parsingModel || null,
        agent_model: agentModel || null,
        presentation_model: presentationModel || null,
        global_agent_role: globalRole.trim() || null,
        images,
        use_semantic_cache: useCache,
        session_uuid: sessionUUID || null,
      });
      setResult(data);
      if (loadChatList) loadChatList();
    } catch (err) {
      setError(err?.response?.data?.detail || err.message || 'Cluster calistirilamadi.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ maxWidth: 1400, width: '100%', margin: '0 auto', padding: '32px 36px 48px', display: 'grid', gap: 24, boxSizing: 'border-box' }}>
      <div style={cardStyle}>
        <h1 style={{ margin: 0, fontFamily: 'var(--font-headline)' }}>Cluster</h1>
        <p style={{ margin: '10px 0 0', color: 'var(--color-on-surface-muted)', lineHeight: 1.6 }}>
          MPDE cluster artik acik. Bir hedef verin; sistem adimlari parcali islesin ve tek cikti halinde birlestirsin.
        </p>
      </div>

      <form onSubmit={handleRun} style={{ ...cardStyle, display: 'grid', gap: 16 }}>
        <div style={{ display: 'grid', gap: 8 }}>
          <label htmlFor="cluster-project" style={{ fontSize: 14, fontWeight: 600, color: 'var(--color-on-surface)' }}>
            Proje İsmi
          </label>
          <input
            id="cluster-project"
            value={project}
            onChange={(e) => setProject(e.target.value)}
            style={{
              ...fieldStyle,
              outline: 'none',
              transition: 'border-color 0.2s ease, box-shadow 0.2s ease',
              fontFamily: 'inherit'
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

        <div style={{ display: 'grid', gap: 8 }}>
          <label htmlFor="cluster-goal" style={{ fontSize: 14, fontWeight: 600, color: 'var(--color-on-surface)' }}>
            Hedef
          </label>
          <textarea
            id="cluster-goal"
            value={goal}
            onChange={(e) => setGoal(e.target.value)}
            rows={5}
            placeholder="Örnek: Mevcut SaaS panelini tamamen ücretsiz modda çalışacak şekilde yeniden düzenle."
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
            <label htmlFor="cluster-parse" style={{ fontSize: 14, fontWeight: 600, color: 'var(--color-on-surface)' }}>
              Parsing Model
            </label>
            <CustomSelect
              value={parsingModel}
              onChange={(val) => setParsingModel(val)}
              options={MODEL_OPTIONS}
              placeholder="Otomatik (Router Seçimi)"
            />
          </div>
          <div style={{ display: 'grid', gap: 8 }}>
            <label htmlFor="cluster-agent" style={{ fontSize: 14, fontWeight: 600, color: 'var(--color-on-surface)' }}>
              Agent Model
            </label>
            <CustomSelect
              value={agentModel}
              onChange={(val) => setAgentModel(val)}
              options={MODEL_OPTIONS}
              placeholder="Otomatik (Router Seçimi)"
            />
          </div>
          <div style={{ display: 'grid', gap: 8 }}>
            <label htmlFor="cluster-present" style={{ fontSize: 14, fontWeight: 600, color: 'var(--color-on-surface)' }}>
              Presentation Model
            </label>
            <CustomSelect
              value={presentationModel}
              onChange={(val) => setPresentationModel(val)}
              options={MODEL_OPTIONS}
              placeholder="Otomatik (Router Seçimi)"
            />
          </div>
        </div>

        <div style={{ display: 'grid', gap: 8 }}>
          <label htmlFor="cluster-role" style={{ fontSize: 14, fontWeight: 600, color: 'var(--color-on-surface)' }}>
            Global Agent Rolü
          </label>
          <input
            id="cluster-role"
            value={globalRole}
            onChange={(e) => setGlobalRole(e.target.value)}
            placeholder="Örnek: Kıdemli ürün mimarı"
            style={{ ...fieldStyle, fontFamily: 'inherit' }}
          />
        </div>

        <div style={{ display: 'grid', gap: 8 }}>
          <label htmlFor="cluster-images" style={{ fontSize: 14, fontWeight: 600, color: 'var(--color-on-surface)' }}>
            Görsel Bağlam {images.length > 0 ? `(${images.length} seçili)` : ''}
          </label>
          <input
            id="cluster-images"
            type="file"
            accept="image/*"
            multiple
            onChange={handleImages}
            style={{ ...fieldStyle, padding: 10, fontFamily: 'inherit' }}
          />
        </div>

        {/* Custom Toggle Switch */}
        <div
          onClick={() => setUseCache(!useCache)}
          style={{
            display: 'inline-flex',
            alignItems: 'center',
            gap: 12,
            cursor: 'pointer',
            userSelect: 'none',
            marginTop: 4
          }}
        >
          <div style={{
            width: 44,
            height: 24,
            borderRadius: 999,
            background: useCache ? 'var(--color-primary)' : 'var(--color-surface-high)',
            border: '1px solid var(--color-outline-variant)',
            position: 'relative',
            transition: 'background 0.2s ease'
          }}>
            <div style={{
              width: 18,
              height: 18,
              borderRadius: '50%',
              background: '#ffffff',
              position: 'absolute',
              top: 2,
              left: useCache ? 22 : 2,
              transition: 'left 0.2s ease',
              boxShadow: '0 2px 4px rgba(0,0,0,0.2)'
            }} />
          </div>
          <span style={{ fontSize: 14, fontWeight: 600, color: 'var(--color-on-surface)' }}>
            Semantik cache kullan
          </span>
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
            {loading ? 'Çalışıyor...' : 'Cluster Çalıştır'}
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
          <div style={{ ...cardStyle, display: 'grid', gap: 12 }}>
            <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
              <span style={{ padding: '6px 10px', borderRadius: 999, background: 'var(--color-surface-low)', border: '1px solid var(--color-outline-variant)', fontSize: 12 }}>
                Cache: {String(result.from_cache)}
              </span>
              {result.parsing_model_used && (
                <span style={{ padding: '6px 10px', borderRadius: 999, background: 'var(--color-surface-low)', border: '1px solid var(--color-outline-variant)', fontSize: 12 }}>
                  Parse: {result.parsing_model_used}
                </span>
              )}
              {result.presentation_model_used && (
                <span style={{ padding: '6px 10px', borderRadius: 999, background: 'var(--color-surface-low)', border: '1px solid var(--color-outline-variant)', fontSize: 12 }}>
                  Present: {result.presentation_model_used}
                </span>
              )}
            </div>

            {result.plan?.steps?.length > 0 && (
              <div>
                <h2 style={{ marginBottom: 12, fontSize: 18 }}>Plan</h2>
                <div style={{ display: 'grid', gap: 10 }}>
                  {result.plan.steps.map((step, index) => (
                    <div
                      key={`${step.title}-${index}`}
                      style={{
                        padding: 14,
                        borderRadius: 14,
                        background: 'var(--color-surface-low)',
                        border: '1px solid var(--color-outline-variant)',
                      }}
                    >
                      <div style={{ fontWeight: 800 }}>{index + 1}. {step.title}</div>
                      <div style={{ fontSize: 13, color: 'var(--color-on-surface-muted)', marginTop: 6 }}>
                        {step.role} · {step.type} · {step.difficulty}
                      </div>
                      <div style={{ fontSize: 14, marginTop: 8 }}>{step.purpose}</div>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>

          <div style={cardStyle}>
            <h2 style={{ marginTop: 0, fontSize: 18 }}>Final Cikti</h2>
            <MarkdownRenderer content={result.final || 'Cikti alinamadi.'} />
          </div>
        </>
      )}
    </div>
  );
}
