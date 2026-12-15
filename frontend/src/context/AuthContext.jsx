import React, { createContext, useCallback, useContext, useEffect, useState } from 'react';
import { api, authStorage } from '../services/api';

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  const loadSession = useCallback(async () => {
    const token = authStorage.getToken();
    if (!token) {
      setUser(null);
      setLoading(false);
      return;
    }
    try {
      const me = await api.getMe();
      setUser(me);
    } catch {
      authStorage.clearToken();
      setUser(null);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadSession();
  }, [loadSession]);

  const login = async ({ identifier, password, rememberMe }) => {
    const data = await api.login({ identifier, password, remember_me: rememberMe });
    authStorage.setToken(data.token, rememberMe);
    setUser(data.user);
    return data.user;
  };

  const signup = async ({ fullName, email, password, confirmPassword }) => {
    const data = await api.signup({
      full_name: fullName,
      email,
      password,
      confirm_password: confirmPassword,
    });
    authStorage.setToken(data.token, false);
    setUser(data.user);
    return data.user;
  };

  const logout = async () => {
    try {
      await api.logout();
    } catch {
      // Ignore network failure on logout and clear local session anyway
    }
    authStorage.clearToken();
    setUser(null);
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        setUser,
        loading,
        isAuthenticated: !!user,
        login,
        signup,
        logout,
        refreshUser: loadSession,
      }}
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
