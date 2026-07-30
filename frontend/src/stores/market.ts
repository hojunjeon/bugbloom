import { create } from 'zustand';
import { MarketQuote, IndexQuote, DataStatus } from '@/types';

interface MarketState {
  quotes: Record<string, MarketQuote>;
  indices: IndexQuote[];
  selectedSymbol: string;
  connectionStatus: 'connected' | 'disconnected' | 'connecting';
  lastUpdate: string | null;

  setQuote: (symbol: string, quote: MarketQuote) => void;
  setIndices: (indices: IndexQuote[]) => void;
  setSelectedSymbol: (symbol: string) => void;
  setConnectionStatus: (status: 'connected' | 'disconnected' | 'connecting') => void;
  updateQuotePrice: (symbol: string, price: number, change: number, changePercent: number) => void;
}

const defaultIndices: IndexQuote[] = [
  { symbol: 'SPX', name: 'S&P 500', price: 0, change: 0, changePercent: 0, dataStatus: 'unavailable' as DataStatus },
  { symbol: 'IXIC', name: 'NASDAQ', price: 0, change: 0, changePercent: 0, dataStatus: 'unavailable' as DataStatus },
  { symbol: 'DJI', name: 'DOW', price: 0, change: 0, changePercent: 0, dataStatus: 'unavailable' as DataStatus },
  { symbol: 'KOSPI', name: 'KOSPI', price: 0, change: 0, changePercent: 0, dataStatus: 'unavailable' as DataStatus },
  { symbol: 'KOSDAQ', name: 'KOSDAQ', price: 0, change: 0, changePercent: 0, dataStatus: 'unavailable' as DataStatus },
  { symbol: 'USDKRW', name: 'USD/KRW', price: 0, change: 0, changePercent: 0, dataStatus: 'unavailable' as DataStatus },
  { symbol: 'BTCUSD', name: 'BTC', price: 0, change: 0, changePercent: 0, dataStatus: 'unavailable' as DataStatus },
];

export const useMarketStore = create<MarketState>((set) => ({
  quotes: {},
  indices: defaultIndices,
  selectedSymbol: 'AAPL',
  connectionStatus: 'disconnected',
  lastUpdate: null,

  setQuote: (symbol, quote) =>
    set((state) => ({
      quotes: { ...state.quotes, [symbol]: quote },
      lastUpdate: new Date().toISOString(),
    })),

  setIndices: (indices) => set({ indices }),

  setSelectedSymbol: (symbol) => set({ selectedSymbol: symbol }),

  setConnectionStatus: (status) => set({ connectionStatus: status }),

  updateQuotePrice: (symbol, price, change, changePercent) =>
    set((state) => {
      const existing = state.quotes[symbol];
      if (!existing) return state;
      return {
        quotes: {
          ...state.quotes,
          [symbol]: { ...existing, price, change, changePercent, timestamp: new Date().toISOString() },
        },
        lastUpdate: new Date().toISOString(),
      };
    }),
}));
