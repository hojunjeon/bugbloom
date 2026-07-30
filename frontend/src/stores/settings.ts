import { create } from 'zustand';
import { UserSettings, TradingMode } from '@/types';

interface SettingsState {
  settings: UserSettings;
  isSettingsModalOpen: boolean;

  updateSettings: (partial: Partial<UserSettings>) => void;
  setTradingMode: (mode: TradingMode) => void;
  openSettingsModal: () => void;
  closeSettingsModal: () => void;
  loadSettings: (settings: UserSettings) => void;
}

const defaultSettings: UserSettings = {
  defaultSymbol: 'AAPL',
  tradingMode: 'paper',
  apiKeys: {},
  notifications: {
    priceAlerts: true,
    orderFills: true,
    newsAlerts: false,
    portfolioDigest: true,
  },
  aiModel: 'gpt-4',
  language: 'ko',
  theme: 'dark',
};

export const useSettingsStore = create<SettingsState>((set) => ({
  settings: defaultSettings,
  isSettingsModalOpen: false,

  updateSettings: (partial) =>
    set((state) => ({
      settings: { ...state.settings, ...partial },
    })),

  setTradingMode: (mode) =>
    set((state) => ({
      settings: { ...state.settings, tradingMode: mode },
    })),

  openSettingsModal: () => set({ isSettingsModalOpen: true }),
  closeSettingsModal: () => set({ isSettingsModalOpen: false }),

  loadSettings: (settings) => set({ settings }),
}));
