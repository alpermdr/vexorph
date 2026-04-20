import React, { useState } from 'react';
import { useAuth } from '../context/AuthContext';
import api from '../api/client';
import Button from '../components/ui/Button';
import MarkdownRenderer from '../components/ui/MarkdownRenderer';
import styles from './TeamPage.module.css';

let _agentId = 0;
let _taskId = 0;

export default function TeamPage() {
  const { userKey } = useAuth();

  // Agents: [{ id, role, goal, backstory }]
  const [agents, setAgents] = useState([]);
  // Tasks: [{ id, agentId, description, expected_output }]
  const [tasks, setTasks] = useState([]);

  // New agent form
  const [newRole, setNewRole] = useState('');
  const [newGoal, setNewGoal] = useState('');
  const [newBackstory, setNewBackstory] = useState('');

  const [loading, setLoading] = useState(false);
  const [results, setResults] = useState(null);
  const [error, setError] = useState('');

  // ── Agent CRUD ──
  const addAgent = () => {
    if (!newRole.trim()) return;
    const agent = {
      id: ++_agentId,
      role: newRole.trim(),
      goal: newGoal.trim() || `Fulfill tasks assigned to the ${newRole.trim()} role.`,
      backstory: newBackstory.trim(),
    };
    setAgents(prev => [...prev, agent]);
    setNewRole('');
    setNewGoal('');
    setNewBackstory('');
  };

  const removeAgent = (agentId) => {
    setAgents(prev => prev.filter(a => a.id !== agentId));
    setTasks(prev => prev.filter(t => t.agentId !== agentId));
  };

  // ── Task CRUD ──
  const addTask = (agentId) => {
    setTasks(prev => [...prev, { id: ++_taskId, agentId, description: '', expected_output: '' }]);
  };

  const updateTask = (taskId, field, value) => {
    setTasks(prev => prev.map(t => t.id === taskId ? { ...t, [field]: value } : t));
  };

  const removeTask = (taskId) => {
    setTasks(prev => prev.filter(t => t.id !== taskId));
  };

  const getAgentTasks = (agentId) => tasks.filter(t => t.agentId === agentId);

  // ── Validation ──
  const filledTasks = tasks.filter(t => t.description.trim());
  const canRun = agents.length > 0 && filledTasks.length > 0;

  // ── Execute ──
  const handleRun = async () => {
    if (!canRun) return;
    setLoading(true);
    setError('');
    setResults(null);

    try {
      // Build agent list for the API
      const apiAgents = agents.map(a => ({
        role: a.role,
        goal: a.goal,
        backstory: a.backstory,
      }));

      // Build task list — map each task to its agent index
      const apiTasks = filledTasks.map(t => {
        const agentIdx = agents.findIndex(a => a.id === t.agentId);
        return {
          description: t.description,
          expected_output: t.expected_output || 'Provide a comprehensive, well-structured response.',
          agent_index: agentIdx,
        };
      });

      const res = await api.post('/api/team/run', {
        agents: apiAgents,
        tasks: apiTasks,
        process: 'sequential',
        key: userKey,
      });

      setResults(res.data);
    } catch (err) {
      setError(err.response?.data?.detail || 'Team execution failed. Check your connection or quota.');
    } finally {
      setLoading(false);
    }
  };

  const handleReset = () => {
    setResults(null);
    setError('');
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      addAgent();
    }
  };

  return (
    <div className={styles.root}>
      <header className={styles.header}>
        <div className={styles.headerTitle}>
          <span className="material-symbols-outlined" style={{ fontSize: 28, color: 'var(--color-primary)' }}>groups</span>
          <div>
            <h1>Agent Swarm</h1>
            <p>Create personas, assign multiple tasks, deploy your AI team.</p>
          </div>
        </div>
      </header>

      <div className={styles.content}>
        {/* ── Left: Configuration Panel ── */}
        <div className={styles.configPanel}>

          {/* ── Create New Agent ── */}
          <div className={styles.section}>
            <label className={styles.label}>
              <span className="material-symbols-outlined" style={{ fontSize: 16 }}>person_add</span>
              Create Agent
            </label>
            <div className={styles.createForm}>
              <input
                className={styles.formInput}
                placeholder="Role (e.g. Senior Researcher)"
                value={newRole}
                onChange={e => setNewRole(e.target.value)}
                onKeyDown={handleKeyDown}
                disabled={loading}
              />
              <input
                className={styles.formInput}
                placeholder="Goal (optional — auto-generated if empty)"
                value={newGoal}
                onChange={e => setNewGoal(e.target.value)}
                onKeyDown={handleKeyDown}
                disabled={loading}
              />
              <textarea
                className={styles.formTextarea}
                placeholder="Backstory / personality (optional)"
                value={newBackstory}
                onChange={e => setNewBackstory(e.target.value)}
                disabled={loading}
                rows={2}
              />
              <Button
                size="sm"
                fullWidth
                onClick={addAgent}
                disabled={!newRole.trim() || loading}
                icon="add"
              >
                Add Agent
              </Button>
            </div>
          </div>

          {/* ── Agent List with Tasks ── */}
          {agents.length > 0 && (
            <div className={styles.section}>
              <label className={styles.label}>
                <span className="material-symbols-outlined" style={{ fontSize: 16 }}>assignment</span>
                Agents &amp; Tasks ({agents.length})
              </label>

              <div className={styles.agentList}>
                {agents.map((agent, aIdx) => {
                  const agentTasks = getAgentTasks(agent.id);
                  return (
                    <div key={agent.id} className={styles.agentCard}>
                      {/* Agent Header */}
                      <div className={styles.agentHeader}>
                        <span className={styles.agentIndex}>{aIdx + 1}</span>
                        <div className={styles.agentInfo}>
                          <span className={styles.agentRole}>{agent.role}</span>
                          <span className={styles.agentGoal}>{agent.goal}</span>
                        </div>
                        <button
                          className={styles.removeBtn}
                          onClick={() => removeAgent(agent.id)}
                          disabled={loading}
                          title="Remove agent"
                        >
                          <span className="material-symbols-outlined">close</span>
                        </button>
                      </div>

                      {/* Tasks for this agent */}
                      <div className={styles.agentTasks}>
                        {agentTasks.map((task, tIdx) => (
                          <div key={task.id} className={styles.taskRow}>
                            <div className={styles.taskRowHeader}>
                              <span className={styles.taskBadge}>Task {tIdx + 1}</span>
                              <button
                                className={styles.removeTaskBtn}
                                onClick={() => removeTask(task.id)}
                                disabled={loading}
                              >
                                <span className="material-symbols-outlined">remove_circle_outline</span>
                              </button>
                            </div>
                            <textarea
                              className={styles.taskInput}
                              placeholder="Describe the task..."
                              value={task.description}
                              onChange={e => updateTask(task.id, 'description', e.target.value)}
                              disabled={loading}
                              rows={2}
                            />
                            <input
                              className={styles.expectedInput}
                              placeholder="Expected output format (optional)"
                              value={task.expected_output}
                              onChange={e => updateTask(task.id, 'expected_output', e.target.value)}
                              disabled={loading}
                            />
                          </div>
                        ))}

                        <button
                          className={styles.addTaskBtn}
                          onClick={() => addTask(agent.id)}
                          disabled={loading}
                        >
                          <span className="material-symbols-outlined">add_circle_outline</span>
                          Add Task
                        </button>
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>
          )}

          {/* Execute Button */}
          <div className={styles.actionRow}>
            <Button
              size="lg"
              fullWidth
              onClick={handleRun}
              loading={loading}
              disabled={!canRun}
              icon="rocket_launch"
            >
              DEPLOY SWARM ({agents.length} Agent{agents.length !== 1 ? 's' : ''}, {filledTasks.length} Task{filledTasks.length !== 1 ? 's' : ''})
            </Button>
          </div>

          {error && <div className={styles.errorBanner}>{error}</div>}
        </div>

        {/* ── Right: Output Panel ── */}
        <div className={styles.outputPanel}>
          {loading ? (
            <div className={styles.loadingState}>
              <div className={styles.spinnerWrap}>
                <div className={styles.orbit}></div>
                <div className={styles.orbit2}></div>
                <span className="material-symbols-outlined">groups</span>
              </div>
              <h3>Swarm Executing...</h3>
              <p>Running {filledTasks.length} task{filledTasks.length !== 1 ? 's' : ''} across {agents.length} agent{agents.length !== 1 ? 's' : ''}.</p>
            </div>
          ) : results ? (
            <div className={styles.resultsWrap}>
              <div className={styles.resultHeader}>
                <span className="material-symbols-outlined" style={{ color: 'var(--color-success)' }}>check_circle</span>
                <h2>Swarm Complete</h2>
                <button className={styles.resetBtn} onClick={handleReset}>
                  <span className="material-symbols-outlined">restart_alt</span>
                  New Run
                </button>
              </div>

              {results.tasks && results.tasks.map((task, i) => (
                <div key={i} className={styles.taskResult}>
                  <div className={styles.taskResultHeader}>
                    <span className={styles.agentIndex}>{i + 1}</span>
                    <div>
                      <div className={styles.taskResultRole}>{task.agent_role}</div>
                      <div className={styles.taskResultDesc}>{task.task}</div>
                    </div>
                  </div>
                  <div className={styles.taskResultBody}>
                    <MarkdownRenderer content={task.output} />
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <div className={styles.idleState}>
              <div className={styles.idleGraphic}>
                <span className="material-symbols-outlined" style={{ fontSize: 64, opacity: 0.15 }}>hub</span>
                <div className={styles.idleNodes}>
                  <span className="material-symbols-outlined" style={{ fontSize: 24, opacity: 0.1 }}>person</span>
                  <span className="material-symbols-outlined" style={{ fontSize: 24, opacity: 0.1 }}>person</span>
                  <span className="material-symbols-outlined" style={{ fontSize: 24, opacity: 0.1 }}>person</span>
                </div>
              </div>
              <p>Create agents and assign tasks to begin.</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
