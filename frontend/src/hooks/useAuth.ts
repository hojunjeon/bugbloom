'use client';

import { useEffect } from 'react';
import { useAuthStore } from '@/stores/auth';

export function useAuth() {
  const { user, isAuthenticated, isLoading, error, login, register, logout, loadFromStorage, clearError } =
    useAuthStore();

  useEffect(() => {
    loadFromStorage();
  }, [loadFromStorage]);

  return {
    user,
    isAuthenticated,
    isLoading,
    error,
    login,
    register,
    logout,
    clearError,
  };
}
