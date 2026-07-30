const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

interface ApiError {
  status: number;
  message: string;
  detail?: string;
}

class ApiClient {
  private baseUrl: string;
  private accessToken: string | null = null;

  constructor(baseUrl: string) {
    this.baseUrl = baseUrl;
  }

  setAccessToken(token: string | null) {
    this.accessToken = token;
  }

  getAccessToken(): string | null {
    return this.accessToken;
  }

  private async request<T>(
    method: string,
    path: string,
    body?: unknown,
    options?: RequestInit
  ): Promise<T> {
    const headers: Record<string, string> = {
      'Content-Type': 'application/json',
      ...(options?.headers as Record<string, string>),
    };

    if (this.accessToken) {
      headers['Authorization'] = `Bearer ${this.accessToken}`;
    }

    try {
      const response = await fetch(`${this.baseUrl}${path}`, {
        method,
        headers,
        body: body ? JSON.stringify(body) : undefined,
        ...options,
      });

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        const error: ApiError = {
          status: response.status,
          message: getErrorMessage(response.status),
          detail: errorData.detail || errorData.message,
        };
        throw error;
      }

      if (response.status === 204) {
        return undefined as T;
      }

      return response.json();
    } catch (error) {
      if ((error as ApiError).status) {
        throw error;
      }
      throw {
        status: 0,
        message: '서버에 연결할 수 없습니다. 네트워크를 확인해주세요.',
        detail: (error as Error).message,
      } as ApiError;
    }
  }

  get<T>(path: string, options?: RequestInit): Promise<T> {
    return this.request<T>('GET', path, undefined, options);
  }

  post<T>(path: string, body?: unknown, options?: RequestInit): Promise<T> {
    return this.request<T>('POST', path, body, options);
  }

  put<T>(path: string, body?: unknown, options?: RequestInit): Promise<T> {
    return this.request<T>('PUT', path, body, options);
  }

  delete<T>(path: string, options?: RequestInit): Promise<T> {
    return this.request<T>('DELETE', path, undefined, options);
  }
}

function getErrorMessage(status: number): string {
  switch (status) {
    case 400:
      return '잘못된 요청입니다.';
    case 401:
      return '인증이 필요합니다. 다시 로그인해주세요.';
    case 403:
      return '접근 권한이 없습니다.';
    case 404:
      return '요청한 리소스를 찾을 수 없습니다.';
    case 429:
      return 'API 요청 한도를 초과했습니다. 잠시 후 다시 시도해주세요.';
    case 500:
      return '서버 오류가 발생했습니다.';
    case 503:
      return '서비스가 일시적으로 사용 불가합니다.';
    default:
      return '알 수 없는 오류가 발생했습니다.';
  }
}

// API client instance (declared before usage)
export const api = new ApiClient(API_BASE_URL);

// Auth API - aligned with backend TokenResponse schema
export const authApi = {
  login: (email: string, password: string) =>
    api.post<{ access_token: string; refresh_token: string; token_type: string; expires_in: number; user: { id: string; email: string; name: string } }>(
      '/api/auth/login',
      { email, password }
    ),
  register: (email: string, password: string, name: string) =>
    api.post<{ access_token: string; refresh_token: string; token_type: string; expires_in: number; user: { id: string; email: string; name: string } }>(
      '/api/auth/register',
      { email, password, display_name: name }
    ),
  refresh: (refreshToken: string) =>
    api.post<{ access_token: string; refresh_token: string }>('/api/auth/refresh', { refresh_token: refreshToken }),
  me: () => api.get<{ id: number; email: string; display_name: string | null; is_active: boolean; created_at: string }>('/api/auth/me'),
};

// Market API - aligned with backend routes
export const marketApi = {
  getQuote: (symbol: string) => api.get<unknown>(`/api/market/quote/${symbol}`),
  getChart: (symbol: string, period: string, interval: string) =>
    api.get<unknown>(`/api/market/chart/${symbol}?period=${period}&interval=${interval}`),
  getHistory: (symbol: string, period: string) =>
    api.get<unknown>(`/api/market/history/${symbol}?period=${period}`),
  getIndices: () => api.get<unknown>('/api/market/indices'),
  search: (query: string) => api.get<unknown>(`/api/market/search?q=${query}`),
};

// News API
export const newsApi = {
  getNews: (symbol?: string, limit?: number) => {
    const params = new URLSearchParams();
    if (symbol) params.append('symbol', symbol);
    if (limit) params.append('limit', limit.toString());
    return api.get<unknown>(`/api/news?${params.toString()}`);
  },
  getArticle: (id: string) => api.get<unknown>(`/api/news/${id}`),
};

// Portfolio API - aligned with backend routes
export const portfolioApi = {
  getPortfolio: () => api.get<unknown>('/api/portfolio'),
  getHoldings: () => api.get<unknown>('/api/portfolio/holdings'),
  getPerformance: () => api.get<unknown>('/api/portfolio/performance'),
};

// Watchlist API
export const watchlistApi = {
  getWatchlist: () => api.get<unknown>('/api/watchlist'),
  addSymbol: (symbol: string) => api.post<unknown>('/api/watchlist', { name: symbol, description: '' }),
  removeSymbol: (watchlistId: string) => api.delete<unknown>(`/api/watchlist/${watchlistId}`),
};

// Orders API - aligned with backend routes
export const ordersApi = {
  getOrders: () => api.get<unknown>('/api/orders'),
  placeOrder: (order: unknown) => api.post<unknown>('/api/orders', order),
  cancelOrder: (id: string) => api.delete<unknown>(`/api/orders/${id}`),
};

// Options API
export const optionsApi = {
  getChain: (symbol: string, expiration?: string) => {
    const params = expiration ? `?expiration=${expiration}` : '';
    return api.get<unknown>(`/api/options/chain/${symbol}${params}`);
  },
  getExpirations: (symbol: string) => api.get<unknown>(`/api/options/expirations/${symbol}`),
};

// AI API - aligned with backend routes
export const aiApi = {
  chat: (message: string, conversationId?: string) =>
    api.post<unknown>('/api/ai/chat', { message, conversation_id: conversationId }),
  analyze: (symbol: string) => api.get<unknown>(`/api/ai/analyze/${symbol}`),
};

// Settings API
export const settingsApi = {
  getSettings: () => api.get<unknown>('/api/settings'),
  updateSettings: (settings: unknown) => api.put<unknown>('/api/settings', settings),
  saveLayout: (layout: unknown) => api.put<unknown>('/api/settings', { layout_config: layout }),
  getLayout: () => api.get<unknown>('/api/settings'),
};

export default api;
