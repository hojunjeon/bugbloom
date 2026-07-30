import { create } from 'zustand';
import { User, AuthTokens } from '@/types';
import { api, authApi } from '@/lib/api';

interface AuthState {
  user: User | null;
  tokens: AuthTokens | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  error: string | null;

  login: (email: string, password: string) => Promise<void>;
  register: (email: string, password: string, name: string) => Promise<void>;
  logout: () => void;
  setTokens: (tokens: AuthTokens) => void;
  loadFromStorage: () => void;
  clearError: () => void;
}

export const useAuthStore = create<AuthState>((set, get) => ({
  user: null,
  tokens: null,
  isAuthenticated: false,
  isLoading: false,
  error: null,

  login: async (email: string, password: string) => {
    set({ isLoading: true, error: null });
    try {
      const response = await authApi.login(email, password);
      const tokens: AuthTokens = {
        accessToken: response.access_token,
        refreshToken: response.refresh_token,
      };
      const user: User = {
        id: response.user?.id || '',
        email: response.user?.email || email,
        name: response.user?.name || '',
        createdAt: new Date().toISOString(),
      };

      api.setAccessToken(tokens.accessToken);
      localStorage.setItem('auth_tokens', JSON.stringify(tokens));
      localStorage.setItem('auth_user', JSON.stringify(user));

      set({ user, tokens, isAuthenticated: true, isLoading: false });
    } catch (error: unknown) {
      const errMsg = (error as { detail?: string; message?: string }).detail
        || (error as { message?: string }).message
        || '로그인에 실패했습니다.';
      set({ error: errMsg, isLoading: false });
    }
  },

  register: async (email: string, password: string, name: string) => {
    set({ isLoading: true, error: null });
    try {
      const response = await authApi.register(email, password, name);
      const tokens: AuthTokens = {
        accessToken: response.access_token,
        refreshToken: response.refresh_token,
      };
      const user: User = {
        id: response.user?.id || '',
        email: response.user?.email || email,
        name: response.user?.name || name,
        createdAt: new Date().toISOString(),
      };

      api.setAccessToken(tokens.accessToken);
      localStorage.setItem('auth_tokens', JSON.stringify(tokens));
      localStorage.setItem('auth_user', JSON.stringify(user));

      set({ user, tokens, isAuthenticated: true, isLoading: false });
    } catch (error: unknown) {
      const errMsg = (error as { detail?: string; message?: string }).detail
        || (error as { message?: string }).message
        || '회원가입에 실패했습니다.';
      set({ error: errMsg, isLoading: false });
    }
  },

  logout: () => {
    api.setAccessToken(null);
    localStorage.removeItem('auth_tokens');
    localStorage.removeItem('auth_user');
    set({ user: null, tokens: null, isAuthenticated: false });
  },

  setTokens: (tokens: AuthTokens) => {
    api.setAccessToken(tokens.accessToken);
    localStorage.setItem('auth_tokens', JSON.stringify(tokens));
    set({ tokens });
  },

  loadFromStorage: () => {
    try {
      const tokensStr = localStorage.getItem('auth_tokens');
      const userStr = localStorage.getItem('auth_user');
      if (tokensStr && userStr) {
        const tokens: AuthTokens = JSON.parse(tokensStr);
        const user: User = JSON.parse(userStr);
        api.setAccessToken(tokens.accessToken);
        set({ user, tokens, isAuthenticated: true });
      }
    } catch {
      // Invalid stored data, clear it
      localStorage.removeItem('auth_tokens');
      localStorage.removeItem('auth_user');
    }
  },

  clearError: () => set({ error: null }),
}));
