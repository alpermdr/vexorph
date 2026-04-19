import React, { useState } from 'react';
import { useAuth } from '../context/AuthContext';
import api from '../api/client';
import Button from '../components/ui/Button';
import MarkdownRenderer from '../components/ui/MarkdownRenderer';
import styles from './ClusterPage.module.css';

export default function ClusterPage() {
  const { userKey } = useAuth();
  const [prompt, setPrompt] = useState('');
  const [stepCount, setStepCount] = useState(3);
  const [loading, setLoading] = useState(false);
  const [results, setResults] = useState(null);
  const [error, setError] = useState('');

  const handleProcess = async () => {
    if (!prompt.trim()) return;
    setLoading(true);
    setError('');
    setResults(null);

    try {
      // Endpoint /mpde/process from backend main.py
      const payload = {
        key: userKey,
        complex_query: prompt,
        orchestration_steps: stepCount
      };

      const res = await api.post('/mpde/process', payload);
      setResults(res.data);
    } catch (err) {
      setError(err.response?.data?.detail || 'Cluster processing failed. The node might be unreachable or you exceeded your quota.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className={styles.root}>
      <header className={styles.header}>
        <div className={styles.headerTitle}>
          <span className="material-symbols-outlined" style={{ fontSize: 28, color: 'var(--color-primary)' }}>hub</span>
          <div>
            <h1>VexaCluster MPDE</h1>
            <p>Multi-Phase Distributed Execution Environment</p>
          </div>
        </div>
      </header>

      <div className={styles.content}>
        <div className={styles.configPanel}>
          <div className={styles.panelSection}>
            <label className={styles.label}>Complex Objective</label>
            <textarea 
              className={styles.textarea}
              placeholder="Define a complex task that requires multi-step reasoning, research, and synthesis..."
              value={prompt}
              onChange={(e) => setPrompt(e.target.value)}
              disabled={loading}
              rows={4}
            />
          </div>

          <div className={styles.panelSection}>
            <label className={styles.label}>Execution Depth (Steps: {stepCount})</label>
            <div className={styles.sliderWrap}>
              <input 
                type="range" 
                min="1" max="10" 
                value={stepCount} 
                onChange={(e) => setStepCount(parseInt(e.target.value))}
                disabled={loading}
                className={styles.range}
              />
              <div className={styles.sliderMarks}>
                <span>1</span>
                <span>5</span>
                <span>10</span>
              </div>
            </div>
            <p className={styles.hint}>Higher depth consumes exponentially more tokens via the MPDE multiplier matrix.</p>
          </div>

          <div className={styles.actionRow}>
            <Button 
              size="lg" 
              fullWidth 
              onClick={handleProcess} 
              loading={loading}
              disabled={!prompt.trim()}
              icon="memory"
            >
              INITIALIZE CLUSTER RUN
            </Button>
          </div>
          
          {error && <div className={styles.errorBanner}>{error}</div>}
        </div>

        <div className={styles.outputPanel}>
          {loading ? (
            <div className={styles.loadingState}>
              <div className={styles.spinnerWrap}>
                <div className={styles.orbit}></div>
                <div className={styles.orbit2}></div>
                <span className="material-symbols-outlined">memory</span>
              </div>
              <h3>Cluster Computing...</h3>
              <p>Distributing task across {stepCount} nodes. Awaiting consensus.</p>
            </div>
          ) : results ? (
            <div className={styles.resultsWrap}>
              <div className={styles.resultHeader}>
                <span className="material-symbols-outlined" style={{ color: 'var(--color-success)' }}>check_circle</span>
                <h2>Synthesis Complete</h2>
                <div className={styles.stats}>
                  <div className={styles.statItem}>
                    <span>COST</span>
                    <strong>${results.total_cost?.toFixed(5)}</strong>
                  </div>
                  <div className={styles.statItem}>
                    <span>TOKENS</span>
                    <strong>{results.tokens_used?.toLocaleString() || (results.base_tokens * results.mpde_multiplier).toLocaleString()}</strong>
                  </div>
                  <div className={styles.statItem}>
                    <span>MULTIPLIER</span>
                    <strong>{results.mpde_multiplier}x</strong>
                  </div>
                </div>
              </div>
              <div className={styles.resultBody}>
                <MarkdownRenderer content={results.synthesis} />
              </div>
              
              {results.sub_tasks && results.sub_tasks.length > 0 && (
                <div className={styles.subtasks}>
                  <h3>Sub-Task Traces</h3>
                  {results.sub_tasks.map((task, i) => (
                    <div key={i} className={styles.subtaskItem}>
                      <span className={styles.taskNode}>Node_{i+1}</span>
                      <span>{task}</span>
                    </div>
                  ))}
                </div>
              )}
            </div>
          ) : (
            <div className={styles.idleState}>
              <span className="material-symbols-outlined" style={{ fontSize: 64, opacity: 0.2 }}>schema</span>
              <p>System idle. Define an objective to begin.</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
