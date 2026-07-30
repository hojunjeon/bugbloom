'use client';

import React from 'react';
import { useMarketStore } from '@/stores/market';
import { formatNumber, formatPercent, formatLargeNumber, getPriceColorClass } from '@/lib/utils';
import DataStatusBadge from '@/components/common/DataStatusBadge';
import EmptyState from '@/components/common/EmptyState';

export default function QuoteWidget() {
  const { selectedSymbol, quotes } = useMarketStore();
  const quote = quotes[selectedSymbol];

  if (!quote) {
    return (
      <div className="h-full flex flex-col">
        <div className="flex items-center justify-between mb-2">
          <span className="font-mono text-sm font-bold text-terminal-text">{selectedSymbol}</span>
          <DataStatusBadge status="unavailable" />
        </div>
        <EmptyState
          title="데이터 없음"
          description="시장 데이터를 불러올 수 없습니다. API 연결을 확인해주세요."
          icon="data"
        />
      </div>
    );
  }

  const priceColorClass = getPriceColorClass(quote.change);

  return (
    <div className="h-full flex flex-col">
      {/* Symbol & Status */}
      <div className="flex items-center justify-between mb-2">
        <div>
          <span className="font-mono text-sm font-bold text-terminal-text">{quote.symbol}</span>
          <span className="text-xs text-terminal-text-muted ml-2">{quote.name}</span>
        </div>
        <DataStatusBadge status={quote.dataStatus} />
      </div>

      {/* Price */}
      <div className="mb-3">
        <div className={`font-mono text-2xl font-bold ${priceColorClass}`}>
          {formatNumber(quote.price)}
        </div>
        <div className={`font-mono text-sm ${priceColorClass}`}>
          {quote.change >= 0 ? '+' : ''}
          {formatNumber(quote.change)} ({formatPercent(quote.changePercent)})
        </div>
      </div>

      {/* Details Grid */}
      <div className="grid grid-cols-2 gap-x-4 gap-y-1 text-xs">
        <div className="flex justify-between">
          <span className="text-terminal-text-muted">시가</span>
          <span className="font-mono text-terminal-text">{formatNumber(quote.open)}</span>
        </div>
        <div className="flex justify-between">
          <span className="text-terminal-text-muted">거래량</span>
          <span className="font-mono text-terminal-text">{formatLargeNumber(quote.volume)}</span>
        </div>
        <div className="flex justify-between">
          <span className="text-terminal-text-muted">고가</span>
          <span className="font-mono text-terminal-green">{formatNumber(quote.high)}</span>
        </div>
        <div className="flex justify-between">
          <span className="text-terminal-text-muted">시가총액</span>
          <span className="font-mono text-terminal-text">
            {quote.marketCap ? formatLargeNumber(quote.marketCap) : '---'}
          </span>
        </div>
        <div className="flex justify-between">
          <span className="text-terminal-text-muted">저가</span>
          <span className="font-mono text-terminal-red">{formatNumber(quote.low)}</span>
        </div>
        <div className="flex justify-between">
          <span className="text-terminal-text-muted">전일종가</span>
          <span className="font-mono text-terminal-text">{formatNumber(quote.previousClose)}</span>
        </div>
      </div>
    </div>
  );
}
