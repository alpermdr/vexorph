import React, { createContext, useContext, useState, useEffect } from 'react';
import api from '../api/client';

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [userKey, setUserKey] = useState(() => localStorage.getItem('vexorph_key') || null);
  const [isAuthenticated, setIsAuthenticated] = useState(() => !!localStorage.getItem('vexorph_key'));

  const login = (key) => {
    localStorage.setItem('vexorph_key', key);
    setUserKey(key);
    setIsAuthenticated(true);
  };

  const logout = async () => {
    try {
      // Fire and forget logout call to backend
      api.post('/api/logout').catch(err => console.error('Backend logout failed:', err));

      localStorage.removeItem('vexorph_key');

      // Clear all client-side cookies
      const cookies = document.cookie.split(";");
      for (let i = 0; i < cookies.length; i++) {
        const cookie = cookies[i];
        const eqPos = cookie.indexOf("=");
        const name = eqPos > -1 ? cookie.substr(0, eqPos) : cookie;
        document.cookie = name + "=;expires=Thu, 01 Jan 1970 00:00:00 GMT;path=/";
      }

      setUserKey(null);
      setIsAuthenticated(false);
    } catch (error) {
      console.error('Error during logout:', error);
    }
  };

  return (
    <AuthContext.Provider value={{ userKey, isAuthenticated, login, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export const useAuth = () => {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error('useAuth must be used inside AuthProvider');
  return ctx;
};
