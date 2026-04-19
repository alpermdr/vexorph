import React, { createContext, useContext, useState, useEffect } from 'react';

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [userKey, setUserKey] = useState(() => localStorage.getItem('vexorph_key') || null);
  const [isAuthenticated, setIsAuthenticated] = useState(() => !!localStorage.getItem('vexorph_key'));

  const login = (key) => {
    localStorage.setItem('vexorph_key', key);
    setUserKey(key);
    setIsAuthenticated(true);
  };

  const logout = () => {
    localStorage.removeItem('vexorph_key');
    setUserKey(null);
    setIsAuthenticated(false);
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
