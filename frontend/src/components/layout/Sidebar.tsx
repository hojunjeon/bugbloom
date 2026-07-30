'use client';

import React from 'react';
import { useLayoutStore } from '@/stores/layout';
import { useMarketStore } from '@/stores/market';

interface SidebarItem {
  symbol: string;
  name: string;
}

const defaultWatchlist: SidebarItem[] = [
  { symbol: 'AAPL', name: 'Apple Inc.' },
  { symbol: 'MSFT', name: 'Microsoft' },
  { symbol: 'GOOGL', name: 'Alphabet' },
  { symbol: 'AMZN', name: 'Amazon' },
  { symbol: 'TSLA', name: 'Tesla' },
  { symbol: 'NVDA', name: 'NVIDIA' },
  { symbol: 'META', name: 'Meta' },
  { symbol: '005930.KS', name: '삼성전자' },
  { symbol: '000660.KS', name: 'SK하이닉스' },
];

export default function Sidebar() {
  const { sidebarOpen } = useLayoutStore();
  const { setSelectedSymbol, selectedSymbol } = useMarketStore();

  if (!sidebarOpen) return null;

  return (
    <aside className="w-48 bg-terminal-bg-secondary border-r border-terminal-border flex flex-col shrink-0">
      {/* Sidebar Header */}
      <div className="px-3 py-2 border-b border-terminal-border">
        <h3 className="text-xs font-medium text-terminal-text-muted uppercase tracking-wider">
          관심종목
        </h3>
      </div>

      {/* Watchlist */}
      <div className="flex-1 overflow-y-auto">
        {defaultWatchlist.map((item) => (
          <button
            key={item.symbol}
            onClick={() => setSelectedSymbol(item.symbol)}
            className={`w-full px-3 py-1.5 text-left transition-colors ${
              selectedSymbol === item.symbol
                ? 'bg-terminal-blue/10 border-l-2 border-terminal-blue'
                : 'hover:bg-terminal-bg-tertiary border-l-2 border-transparent'
            }`}
          >
            <div className="text-xs font-mono text-terminal-text">{item.symbol}</div>
            <div className="text-xxs text-terminal-text-dim truncate">{item.name}</div>
          </button>
        ))}
      </div>

      {/* Sidebar Footer */}
      <div className="px-3 py-2 border-t border-terminal-border">
        <span className="text-xxs text-terminal-text-dim">
          종목을 클릭하여 선택
        </span>
      </div>
    </aside>
  );
}
