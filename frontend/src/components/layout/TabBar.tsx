'use client';

import React from 'react';
import { useLayoutStore } from '@/stores/layout';

interface Tab {
  id: string;
  label: string;
  labelKr: string;
}

const tabs: Tab[] = [
  { id: 'market', label: 'Market', labelKr: '시장' },
  { id: 'monitor', label: 'Monitor', labelKr: '모니터' },
  { id: 'chart', label: 'Chart', labelKr: '차트' },
  { id: 'news', label: 'News', labelKr: '뉴스' },
  { id: 'portfolio', label: 'Portfolio', labelKr: '포트폴리오' },
  { id: 'options', label: 'Options', labelKr: '옵션' },
  { id: 'orders', label: 'Orders', labelKr: '주문' },
  { id: 'ai', label: 'AI', labelKr: 'AI' },
];

export default function TabBar() {
  const { activeTab, setActiveTab } = useLayoutStore();

  return (
    <div className="flex items-center h-7 bg-terminal-bg border-b border-terminal-border px-2">
      {tabs.map((tab) => (
        <button
          key={tab.id}
          onClick={() => setActiveTab(tab.id)}
          className={`px-3 py-1 text-xs font-medium transition-colors border-b-2 ${
            activeTab === tab.id
              ? 'text-terminal-blue border-terminal-blue bg-terminal-bg-secondary'
              : 'text-terminal-text-muted border-transparent hover:text-terminal-text hover:border-terminal-border'
          }`}
        >
          {tab.labelKr}
        </button>
      ))}
    </div>
  );
}
