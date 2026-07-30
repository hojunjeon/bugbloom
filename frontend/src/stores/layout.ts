import { create } from 'zustand';
import { LayoutConfig, PanelConfig } from '@/types';

interface LayoutState {
  currentLayout: LayoutConfig;
  savedLayouts: LayoutConfig[];
  activeTab: string;
  sidebarOpen: boolean;

  setLayout: (layout: LayoutConfig) => void;
  updatePanels: (panels: PanelConfig[]) => void;
  setActiveTab: (tab: string) => void;
  toggleSidebar: () => void;
  setSidebarOpen: (open: boolean) => void;
  saveLayout: (name: string) => void;
  loadLayout: (id: string) => void;
  resetLayout: () => void;
}

const defaultLayout: LayoutConfig = {
  id: 'default',
  name: '기본 레이아웃',
  panels: [
    { i: 'quote', x: 0, y: 0, w: 4, h: 4, minW: 3, minH: 3, widget: 'quote' },
    { i: 'chart', x: 4, y: 0, w: 8, h: 8, minW: 4, minH: 4, widget: 'chart' },
    { i: 'news', x: 0, y: 4, w: 4, h: 4, minW: 3, minH: 3, widget: 'news' },
    { i: 'watchlist', x: 0, y: 8, w: 4, h: 4, minW: 3, minH: 3, widget: 'watchlist' },
    { i: 'portfolio', x: 4, y: 8, w: 4, h: 4, minW: 3, minH: 3, widget: 'portfolio' },
    { i: 'order', x: 8, y: 8, w: 4, h: 4, minW: 3, minH: 3, widget: 'order' },
  ],
};

export const useLayoutStore = create<LayoutState>((set, get) => ({
  currentLayout: defaultLayout,
  savedLayouts: [defaultLayout],
  activeTab: 'market',
  sidebarOpen: true,

  setLayout: (layout) => set({ currentLayout: layout }),

  updatePanels: (panels) =>
    set((state) => ({
      currentLayout: { ...state.currentLayout, panels },
    })),

  setActiveTab: (tab) => set({ activeTab: tab }),

  toggleSidebar: () => set((state) => ({ sidebarOpen: !state.sidebarOpen })),

  setSidebarOpen: (open) => set({ sidebarOpen: open }),

  saveLayout: (name) => {
    const current = get().currentLayout;
    const newLayout: LayoutConfig = {
      ...current,
      id: `layout_${Date.now()}`,
      name,
    };
    set((state) => ({
      savedLayouts: [...state.savedLayouts, newLayout],
    }));
  },

  loadLayout: (id) => {
    const layout = get().savedLayouts.find((l) => l.id === id);
    if (layout) {
      set({ currentLayout: layout });
    }
  },

  resetLayout: () => set({ currentLayout: defaultLayout }),
}));
