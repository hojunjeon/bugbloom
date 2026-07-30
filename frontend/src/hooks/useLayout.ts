'use client';

import { useCallback } from 'react';
import { useLayoutStore } from '@/stores/layout';
import { settingsApi } from '@/lib/api';
import { useAuthStore } from '@/stores/auth';
import { LayoutConfig } from '@/types';

export function useLayout() {
  const {
    currentLayout,
    savedLayouts,
    activeTab,
    sidebarOpen,
    setLayout,
    updatePanels,
    setActiveTab,
    toggleSidebar,
    saveLayout,
    loadLayout,
    resetLayout,
  } = useLayoutStore();

  const { isAuthenticated } = useAuthStore();

  const saveLayoutToServer = useCallback(async () => {
    if (!isAuthenticated) return;
    try {
      await settingsApi.saveLayout(currentLayout);
    } catch {
      // Silently fail - layout is still saved locally
    }
  }, [isAuthenticated, currentLayout]);

  const loadLayoutFromServer = useCallback(async () => {
    if (!isAuthenticated) return;
    try {
      const data = await settingsApi.getLayout();
      if (data) {
        setLayout(data as LayoutConfig);
      }
    } catch {
      // Use default layout
    }
  }, [isAuthenticated, setLayout]);

  return {
    currentLayout,
    savedLayouts,
    activeTab,
    sidebarOpen,
    updatePanels,
    setActiveTab,
    toggleSidebar,
    saveLayout,
    loadLayout,
    resetLayout,
    saveLayoutToServer,
    loadLayoutFromServer,
  };
}
