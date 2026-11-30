import React, { Suspense, lazy, Component } from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import AppShell from './components/layout/AppShell';

const LandingPage  = lazy(() => import('./pages/LandingPage'));
const SuccessPage  = lazy(() => import('./pages/SuccessPage'));
const ChatPage     = lazy(() => import('./pages/ChatPage'));
const SettingsPage = lazy(() => import('./pages/SettingsPage'));
const ClusterPage  = lazy(() => import('./pages/ClusterPage'));
const TeamPage     = lazy(() => import('./pages/TeamPage'));
const KVKKPage     = lazy(() => import('./pages/KVKKPage'));

const PageFallback = () => (
  <div style={{ minHeight: '100vh', background: 'var(--color-bg)' }} />
);

class ErrorBoundary extends Component {
  constructor(props) {
    super(props);
    this.state = { hasError: false, error: null, errorInfo: null };
  }

  static getDerivedStateFromError(error) {
    return { hasError: true, error };
  }

  componentDidCatch(error, errorInfo) {
    console.error('💥 React ErrorBoundary caught an error:', error, errorInfo);
    this.setState({ errorInfo });
  }

  render() {
    if (this.state.hasError) {
      return (
        <div style={{
          minHeight: '100vh',
          background: 'var(--color-bg)',
          color: 'var(--color-on-surface)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          padding: '40px 20px',
          fontFamily: 'var(--font-body)'
        }}>
          <div style={{
            maxWidth: 560,
            background: 'var(--color-surface)',
            border: '1px solid var(--color-outline-variant)',
            borderRadius: 20,
            padding: 40,
            textAlign: 'center'
          }}>
            <div style={{
              fontSize: 56,
              marginBottom: 16
            }}>💥</div>
            <h1 style={{
              margin: '0 0 8px',
              fontSize: 24,
              fontFamily: 'var(--font-headline)',
              color: 'var(--color-error)'
            }}>
              Uygulama Çalıştırılamadı
            </h1>
            <p style={{
              margin: '0 0 24px',
              color: 'var(--color-on-surface-muted)',
              lineHeight: 1.6
            }}>
              Bir çalışma hatası oluştu. Lütfen sayfayı yenileyin veya konsoldaki hataları kontrol edin.
            </p>
            {this.state.error && (
              <pre style={{
                textAlign: 'left',
                background: '#000',
                color: '#f87171',
                padding: 16,
                borderRadius: 10,
                fontSize: 12,
                fontFamily: 'var(--font-mono)',
                overflowX: 'auto',
                margin: '0 0 24px'
              }}>
{String(this.state.error)}
              </pre>
            )}
            <button
              onClick={() => window.location.reload()}
              style={{
                background: 'var(--color-primary)',
                color: '#fff',
                border: 'none',
                padding: '12px 28px',
                borderRadius: 999,
                fontWeight: 700,
                cursor: 'pointer'
              }}
            >
              ↻ Sayfayı Yenile
            </button>
          </div>
        </div>
      );
    }
    return this.props.children;
  }
}

export default function App() {
  return (
    <ErrorBoundary>
      <BrowserRouter>
        <Suspense fallback={<PageFallback />}>
          <Routes>
            {/* Public */}
            <Route path="/" element={<LandingPage />} />
            <Route path="/kvkk" element={<KVKKPage />} />
            <Route path="/success" element={<SuccessPage />} />

            <Route path="/login" element={<Navigate to="/dashboard/chat" replace />} />
            <Route path="/register" element={<Navigate to="/dashboard/chat" replace />} />

            <Route path="/dashboard" element={<AppShell />}>
              <Route index element={<Navigate to="chat" replace />} />
              <Route path="chat"     element={<ChatPage />} />
              <Route path="cluster"  element={<ClusterPage />} />
              <Route path="team"     element={<TeamPage />} />
              <Route path="settings" element={<SettingsPage />} />
            </Route>

            {/* Fallback */}
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </Suspense>
      </BrowserRouter>
    </ErrorBoundary>
  );
}
