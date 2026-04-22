import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { useAuth } from './context/AuthContext';

// Layout
import AppShell from './components/layout/AppShell';

// Pages
import LandingPage from './pages/LandingPage';
import LoginPage from './pages/LoginPage';
import ChatPage from './pages/ChatPage';
import SettingsPage from './pages/SettingsPage';
import ClusterPage from './pages/ClusterPage';
import TeamPage from './pages/TeamPage';
import PurchasePage from './pages/PurchasePage';
import UsagePage from './pages/UsagePage';
import KVKKPage from './pages/KVKKPage';

export default function App() {
  const { isAuthenticated } = useAuth();

  return (
    <BrowserRouter>
      <Routes>
        {/* Public Routes */}
        <Route path="/" element={<LandingPage />} />
        <Route 
          path="/login" 
          element={isAuthenticated ? <Navigate to="/dashboard/chat" replace /> : <LoginPage />} 
        />
        <Route path="/kvkk" element={<KVKKPage />} />

        {/* Protected Dashboard Routes */}
        <Route path="/dashboard" element={<AppShell />}>
          <Route index element={<Navigate to="chat" replace />} />
          <Route path="chat" element={<ChatPage />} />
          <Route path="cluster" element={<ClusterPage />} />
          <Route path="team" element={<TeamPage />} />
          <Route path="purchase" element={<PurchasePage />} />
          <Route path="settings" element={<SettingsPage />} />
          <Route path="usage" element={<UsagePage />} />
        </Route>

        {/* Fallback */}
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </BrowserRouter>
  );
}
