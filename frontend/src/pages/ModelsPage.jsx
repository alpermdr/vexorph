import React from 'react';
import StatusChip from '../components/ui/StatusChip';
import styles from './ModelsPage.module.css';

const MOCK_MODELS = [
  { id: 'gpt-4o', provider: 'OpenAI', status: 'online', latency: '24ms', cost: '$5.00/1M', tags: ['High Accuracy', 'Vision'] },
  { id: 'gpt-4-turbo', provider: 'OpenAI', status: 'online', latency: '42ms', cost: '$10.00/1M', tags: ['High Context'] },
  { id: 'claude-3-5-sonnet', provider: 'Anthropic', status: 'online', latency: '18ms', cost: '$3.00/1M', tags: ['Speed', 'Code'] },
  { id: 'claude-3-opus', provider: 'Anthropic', status: 'online', latency: '120ms', cost: '$15.00/1M', tags: ['Reasoning'] },
  { id: 'gemini-1.5-pro', provider: 'Google', status: 'online', latency: '35ms', cost: '$7.00/1M', tags: ['Multimodal'] },
  { id: 'gemini-1.5-flash', provider: 'Google', status: 'online', latency: '12ms', cost: '$0.35/1M', tags: ['Ultra-fast'] },
  { id: 'llama-3-70b', provider: 'Meta (Groq)', status: 'offline', latency: '--', cost: '$0.50/1M', tags: ['Open Source'] },
];

export default function ModelsPage() {
  return (
    <div className={styles.root}>
      <header className={styles.header}>
        <div className={styles.headerLeft}>
          <h1 className={styles.title}>Model Directory</h1>
          <p className={styles.subtitle}>Configured endpoints for dynamic orchestration routing.</p>
        </div>
        <div className={styles.headerRight}>
          <div className={styles.metric}>
            <span>Active Nodes</span>
            <strong>6/7</strong>
          </div>
          <div className={styles.metric}>
            <span>Avg Latency</span>
            <strong>41ms</strong>
          </div>
        </div>
      </header>

      <div className={styles.content}>
        <div className={styles.tableWrap}>
          <table className={styles.table}>
            <thead>
              <tr>
                <th>Model ID</th>
                <th>Provider</th>
                <th>Status</th>
                <th>Avg Latency</th>
                <th>Cost (Input)</th>
                <th>Capabilities</th>
              </tr>
            </thead>
            <tbody>
              {MOCK_MODELS.map((m) => (
                <tr key={m.id} className={m.status === 'offline' ? styles.offlineRow : ''}>
                  <td>
                    <span className={styles.modelId}>{m.id}</span>
                  </td>
                  <td>{m.provider}</td>
                  <td>
                    <StatusChip 
                      label={m.status.toUpperCase()} 
                      status={m.status} 
                    />
                  </td>
                  <td className={styles.mono}>{m.latency}</td>
                  <td className={styles.mono}>{m.cost}</td>
                  <td>
                    <div className={styles.tags}>
                      {m.tags.map(t => (
                        <span key={t} className={styles.tag}>{t}</span>
                      ))}
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
