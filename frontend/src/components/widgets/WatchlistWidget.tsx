'use client';

import React from 'react';
import { useMarketStore } from '@/stores/market';
import { WatchlistItem } from '@/types';
import { formatNumber, formatPercent, getPriceColorClass } from '@/lib/utils';
import DataStatusBadge from '@/components/common/DataStatusBadge';
import EmptyState from '@/components/common/EmptyState';

// Placeholder watchlist items showing unavailable state
const placeholderItems: WatchlistItem[] = [
  { symbol: 'AAPL', name: 'Apple Inc.', price: 0, change: 0, changePercent: 0, sparkline: [], dataStatus: 'unavailable' },
  { symbol: 'MSFT', name: 'Microsoft', price: 0, change: 0, changePercent: 0, sparkline: [], dataStatus: 'unavailable' },
  { symbol: 'GOOGL', name: 'Alphabet', price: 0, change: 0, changePercent: 0, sparkline: [], dataStatus: 'unavailable' },
  { symbol: 'AMZN', name: 'Amazon', price: 0, change: 0, changePercent: 0, sparkline: [], dataStatus: 'unavailable' },
  { symbol: 'TSLA', name: 'Tesla', price: 0, change: 0, changePercent: 0, sparkline: [], dataStatus: 'unavailable' },
  { symbol: 'NVDA', name: 'NVIDIA', price: 0, change: 0, changePercent: 0, sparkline: [], dataStatus: 'unavailable' },
];

export default function WatchlistWidget() {
  const { setSelectedSymbol, selectedSymbol } = useMarketStore();
  const items = placeholderItems;

  return (
    <div className="h-full flex flex-col">
      {/* Header */}
      <div className="flex items-center justify-between mb-2">
        <span className="text-xs font-medium text-terminal-text-muted">관심종목</span>
        <DataStatusBadge status="unavailable" />
      </div>

      {/* Watchlist */}
      <div className="flex-1 overflow-y-auto">
        {items.map((item) => (
          <div
            key={item.symbol}
            onClick={() => setSelectedSymbol(item.symbol)}
            className={`flex items-center justify-between px-2 py-1.5 cursor-pointer transition-colors rounded-sm ${
              selectedSymbol === item.symbol
                ? 'bg-terminal-blue/10'
                : 'hover:bg-terminal-bg-tertiary/50'
            }`}
          >
            <div className="flex-1">
              <div className="font-mono text-xs text-terminal-text">{item.symbol}</div>
              <div className="text-xxs text-terminal-text-dim truncate">{item.name}</div>
            </div>

            {/* Sparkline placeholder */}
            <div className="w-16 h-6 mx-2 flex items-end gap-px">
              {item.sparkline.length > 0 ? (
                item.sparkline.map((val, idx) => (
                  <div
                    key={idx}
                    className="flex-1 bg-terminal-text-dim/30 rounded-t-sm"
                    style={{ height: `${Math.max(10, val)}%` }}
                  />
                ))
              ) : (
                <div className="w-full h-full flex items-center justify-center">
                  <span className="text-xxs text-terminal-text-dim">---</span>
                </div>
              )}
            </div>

            <div className="text-right">
              {item.dataStatus === 'unavailable' ? (
                <div className="text-xxs text-terminal-text-dim">---</div>
              ) : (
                <>
                  <div className="font-mono text-xs text-terminal-text">{formatNumber(item.price)}</div>
                  <div className={`font-mono text-xxs ${getPriceColorClass(item.change)}`}>
                    {formatPercent(item.changePercent)}
                  </div>
                </>
              )}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
