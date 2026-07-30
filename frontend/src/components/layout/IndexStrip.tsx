'use client';

import React from 'react';
import { useMarketStore } from '@/stores/market';
import { formatNumber, formatPercent, getPriceColorClass } from '@/lib/utils';
import DataStatusBadge from '@/components/common/DataStatusBadge';

export default function IndexStrip() {
  const { indices, connectionStatus } = useMarketStore();

  return (
    <div className="flex items-center h-6 bg-terminal-bg-secondary border-b border-terminal-border px-2 overflow-x-auto">
      {/* Connection Status */}
      <div className="flex items-center mr-3 shrink-0">
        <div
          className={`w-1.5 h-1.5 rounded-full mr-1 ${
            connectionStatus === 'connected'
              ? 'bg-terminal-green'
              : connectionStatus === 'connecting'
              ? 'bg-terminal-yellow animate-pulse'
              : 'bg-terminal-red'
          }`}
        />
        <span className="text-xxs text-terminal-text-dim">
          {connectionStatus === 'connected'
            ? '연결됨'
            : connectionStatus === 'connecting'
            ? '연결중...'
            : '연결 끊김'}
        </span>
      </div>

      {/* Index Quotes */}
      <div className="flex items-center gap-4 overflow-x-auto scrollbar-none">
        {indices.map((index) => (
          <div key={index.symbol} className="flex items-center gap-1.5 shrink-0">
            <span className="text-xxs text-terminal-text-muted font-medium">{index.name}</span>
            {index.dataStatus === 'unavailable' ? (
              <span className="text-xxs text-terminal-text-dim">---</span>
            ) : (
              <>
                <span className="text-xxs font-mono text-terminal-text">
                  {formatNumber(index.price, index.symbol === 'USDKRW' ? 2 : index.price > 1000 ? 0 : 2)}
                </span>
                <span className={`text-xxs font-mono ${getPriceColorClass(index.change)}`}>
                  {formatPercent(index.changePercent)}
                </span>
              </>
            )}
          </div>
        ))}
      </div>

      {/* Data Status */}
      <div className="ml-auto shrink-0 pl-3">
        <DataStatusBadge status={indices[0]?.dataStatus || 'unavailable'} size="xs" />
      </div>
    </div>
  );
}
