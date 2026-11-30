import React from 'react';

export default function KVKKPage() {
  return (
    <div style={{
      maxWidth: 900,
      margin: '0 auto',
      background: 'var(--color-surface)',
      border: '1px solid var(--color-outline-variant)',
      borderRadius: 'var(--radius-xl)',
      padding: 28,
    }}>
      <h1 style={{ margin: 0, fontFamily: 'var(--font-headline)' }}>KVKK</h1>
      <p style={{ margin: '12px 0 0', color: 'var(--color-on-surface-muted)', lineHeight: 1.8 }}>
        Bu sayfa KVKK/Aydınlatma Metni içeriği için ayrılmıştır. Bu paket içinde metnin tam sürümü yer almıyor.
      </p>
    </div>
  );
}

