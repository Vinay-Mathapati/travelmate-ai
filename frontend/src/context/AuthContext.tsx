import React, { createContext, useContext, useEffect, useState } from 'react';
import { api } from '../lib/api';
import type { User } from '../types';

interface AuthContextValue {
  user: User | null;
  loading: boolean;
  authModalOpen: boolean;
  setAuthModalOpen: (open: boolean) => void;
  login: (email: string, password: string) => Promise<void>;
  register: (fullName: string, email: string, password: string, language: string) => Promise<void>;
  loginDemo: () => Promise<void>;
  logout: () => void;
}

const AuthContext = createContext<AuthContextValue | undefined>(undefined);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);
  const [authModalOpen, setAuthModalOpen] = useState(false);

  useEffect(() => {
    const token = localStorage.getItem('travelmate_token');
    if (!token) {
      setLoading(false);
      return;
    }
    api
      .get<User>('/api/auth/me')
      .then((res) => setUser(res.data))
      .catch(() => {
        localStorage.removeItem('travelmate_token');
        setUser(null);
      })
      .finally(() => setLoading(false));
  }, []);

  const login = async (email: string, password: string) => {
    const res = await api.post('/api/auth/login', { email, password });
    localStorage.setItem('travelmate_token', res.data.access_token);
    setUser(res.data.user);
    setAuthModalOpen(false);
  };

  const register = async (fullName: string, email: string, password: string, language: string) => {
    const res = await api.post('/api/auth/register', {
      full_name: fullName,
      email,
      password,
      preferred_language: language,
    });
    localStorage.setItem('travelmate_token', res.data.access_token);
    setUser(res.data.user);
    setAuthModalOpen(false);
  };

  const loginDemo = async () => {
    await login('demo@travelmate.ai', 'TravelMate@2026');
  };

  const logout = () => {
    localStorage.removeItem('travelmate_token');
    setUser(null);
  };

  return (
    <AuthContext.Provider
      value={{ user, loading, authModalOpen, setAuthModalOpen, login, register, loginDemo, logout }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error('useAuth must be used inside AuthProvider');
  return ctx;
}
