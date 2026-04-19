import React from 'react';
import styles from './TeamPage.module.css';

export default function TeamPage() {
  return (
    <div className={styles.root}>
      <header className={styles.header}>
        <h1 className={styles.title}>Agent Swarm</h1>
        <p className={styles.subtitle}>Configure multi-agent topologies and task delegation protocols.</p>
      </header>

      <div className={styles.content}>
        <div className={styles.emptyState}>
          <div className={styles.nodesGraph}>
            <div className={`${styles.node} ${styles.master}`}>
              <span className="material-symbols-outlined">hub</span>
              <span>Orchestrator</span>
            </div>
            
            <svg className={styles.edges} viewBox="0 0 300 150">
              <path d="M150,40 L50,110" className={styles.line} />
              <path d="M150,40 L150,110" className={styles.line} />
              <path d="M150,40 L250,110" className={styles.line} />
            </svg>

            <div className={styles.workers}>
              <div className={`${styles.node} ${styles.worker}`}>
                <span className="material-symbols-outlined">search</span>
                <span>Researcher</span>
              </div>
              <div className={`${styles.node} ${styles.worker}`}>
                <span className="material-symbols-outlined">code</span>
                <span>Coder</span>
              </div>
              <div className={`${styles.node} ${styles.worker}`}>
                <span className="material-symbols-outlined">edit_document</span>
                <span>Writer</span>
              </div>
            </div>
          </div>

          <div className={styles.textWrap}>
            <h2>Swarm Intelligence Module Offline</h2>
            <p>
              The multi-agent swarm functionality is scheduled for release in Vexorph v2.1.<br/>
              It will allow you to deploy autonomous teams of LLMs to solve complex, parallelized tasks.
            </p>
            <button className={styles.notifyBtn}>Join Early Access Waitlist</button>
          </div>
        </div>
      </div>
    </div>
  );
}
