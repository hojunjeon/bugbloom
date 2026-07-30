'use client';

import React, { useState } from 'react';
import { useAuthStore } from '@/stores/auth';
import { formatCurrency, formatPercent, formatNumber, getPriceColorClass } from '@/lib/utils';
import DataStatusBadge from '@/components/common/DataStatusBadge';
import EmptyState from '@/components/common/EmptyState';
import { Holding } from '@/types';

type ViewMode = 'holdings' | 'sectors' | 'performance';

export default function PortfolioWidget() {
  const { isAuthenticated } = useAuthStore();
  const [viewMode, setViewMode] = useState<ViewMode>('holdings');

  if (!isAuthenticated) {
    return (
      <div className="h-full flex flex-col">
        <div className="flex items-center justify-between mb-2">
          <span className="text-xs font-medium text-terminal-text-muted">포트폴리오</span>
        </div>
        <EmptyState
          title="로그인이 필요합니다"
          description="포트폴리오를 보려면 로그인해주세요."
          icon="data"
        />
      </div>
    );
  }

  // Placeholder - no real data
  const holdings: Holding[] = [];
  const totalValue = 0;
  const totalPnL = 0;
  const totalPnLPercent = 0;

  return (
    <div className="h-full flex flex-col">
      {/* Header */}
      <div className="flex items-center justify-between mb-2">
        <div className="flex items-center gap-2">
          <span className="text-xs font-medium text-terminal-text-muted">포트폴리오</span>
          <DataStatusBadge status="unavailable" />
        </div>
        <div className="flex items-center gap-1">
          <button
            onClick={() => setViewMode('holdings')}
            className={`px-1.5 py-0.5 text-xxs rounded-sm ${
              viewMode === 'holdings' ? 'bg-terminal-blue text-white' : 'text-terminal-text-dim'
            }`}
          >
            보유종목
          </button>
          <button
            onClick={() => setViewMode('sectors')}
            className={`px-1.5 py-0.5 text-xxs rounded-sm ${
              viewMode === 'sectors' ? 'bg-terminal-blue text-white' : 'text-terminal-text-dim'
            }`}
          >
            섹터
          </button>
          <button
            onClick={() => setViewMode('performance')}
            className={`px-1.5 py-0.5 text-xxs rounded-sm ${
              viewMode === 'performance' ? 'bg-terminal-blue text-white' : 'text-terminal-text-dim'
            }`}
          >
            성과
          </button>
        </div>
      </div>

      {/* Summary */}
      <div className="grid grid-cols-3 gap-2 mb-3 p-2 bg-terminal-bg rounded-sm border border-terminal-border/50">
        <div>
          <span className="text-xxs text-terminal-text-dim block">총 가치</span>
          <span className="font-mono text-sm text-terminal-text">
            {totalValue > 0 ? formatCurrency(totalValue) : '---'}
          </span>
        </div>
        <div>
          <span className="text-xxs text-terminal-text-dim block">총 손익</span>
          <span className={`font-mono text-sm ${getPriceColorClass(totalPnL)}`}>
            {totalPnL !== 0 ? formatCurrency(totalPnL) : '---'}
          </span>
        </div>
        <div>
          <span className="text-xxs text-terminal-text-dim block">수익률</span>
          <span className={`font-mono text-sm ${getPriceColorClass(totalPnLPercent)}`}>
            {totalPnLPercent !== 0 ? formatPercent(totalPnLPercent) : '---'}
          </span>
        </div>
      </div>

      {/* Holdings Table */}
      {holdings.length === 0 ? (
        <EmptyState
          title="보유 종목 없음"
          description="포트폴리오에 종목을 추가해주세요."
          icon="data"
        />
      ) : (
        <div className="flex-1 overflow-auto">
          <table className="terminal-table">
            <thead>
              <tr>
                <th>종목</th>
                <th>수량</th>
                <th>현재가</th>
                <th>손익</th>
                <th>비중</th>
              </tr>
            </thead>
            <tbody>
              {holdings.map((holding) => (
                <tr key={holding.symbol}>
                  <td>
                    <span className="text-terminal-text">{holding.symbol}</span>
                  </td>
                  <td>{formatNumber(holding.quantity, 0)}</td>
                  <td>{formatCurrency(holding.currentPrice)}</td>
                  <td className={getPriceColorClass(holding.pnl)}>
                    {formatPercent(holding.pnlPercent)}
                  </td>
                  <td>{formatPercent(holding.weight)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
