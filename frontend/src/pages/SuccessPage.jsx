import React from 'react';
import { Link, useNavigate } from 'react-router-dom';

export default function SuccessPage() {
  const navigate = useNavigate();

  return (
    <div style={{ minHeight: '70vh', display: 'grid', placeItems: 'center', textAlign: 'center' }}>
      <div style={{ maxWidth: 720, padding: 20 }}>
        <div style={{
          width: 64,
          height: 64,
          borderRadius: 18,
          margin: '0 auto 16px',
          background: 'rgba(39,201,63,0.12)',
          border: '1px solid rgba(39,201,63,0.25)',
          display: 'grid',
          placeItems: 'center',
          color: 'var(--color-success)',
        }}>
          <span className="material-symbols-outlined" style={{ fontSize: 34 }}>check_circle</span>
        </div>

        <h1 style={{ margin: 0, fontFamily: 'var(--font-headline)' }}>Hazir</h1>
        <p style={{ margin: '12px 0 0', color: 'var(--color-on-surface-muted)' }}>
          Bu acik kaynak surum hesap ve odeme olmadan calisir. Dogrudan calisma alanina gecebilirsiniz.
        </p>

        <div style={{ marginTop: 20, display: 'flex', gap: 12, justifyContent: 'center', flexWrap: 'wrap' }}>
          <button
            type="button"
            onClick={() => navigate('/dashboard/settings')}
            style={{
              padding: '12px 16px',
              borderRadius: 'var(--radius-md)',
              border: '1px solid rgba(38,96,255,0.35)',
              background: 'rgba(38,96,255,0.14)',
              color: 'var(--color-on-surface)',
              cursor: 'pointer',
              fontWeight: 800,
              display: 'inline-flex',
              alignItems: 'center',
              gap: 8,
            }}
          >
            <span className="material-symbols-outlined" style={{ fontSize: 18, color: 'var(--color-primary)' }}>settings</span>
            Ayarlari Ac
          </button>

          <Link
            to="/dashboard/chat"
            style={{
              padding: '12px 16px',
              borderRadius: 'var(--radius-md)',
              border: '1px solid rgba(255,255,255,0.12)',
              background: 'rgba(255,255,255,0.04)',
              color: 'var(--color-on-surface)',
              fontWeight: 800,
              display: 'inline-flex',
              alignItems: 'center',
              gap: 8,
            }}
          >
            <span className="material-symbols-outlined" style={{ fontSize: 18 }}>forum</span>
            Chat'e Don
          </Link>
        </div>
      </div>
    </div>
  );
}
