'use client';

import React, { useState } from 'react';
import { useMarketStore } from '@/stores/market';
import { OptionContract } from '@/types';
import DataStatusBadge from '@/components/common/DataStatusBadge';
import EmptyState from '@/components/common/EmptyState';
import { formatNumber } from '@/lib/utils';

export default function OptionsWidget() {
  const { selectedSymbol } = useMarketStore();
  const [selectedExpiration, setSelectedExpiration] = useState<string>('');
  const [viewMode, setViewMode] = useState<'all' | 'calls' | 'puts'>('all');

  // Placeholder - no real data
  const calls: OptionContract[] = [];
  const puts: OptionContract[] = [];
  const expirations: string[] = [];

  return (
    <div className="h-full flex flex-col">
      {/* Header */}
      <div className="flex items-center justify-between mb-2">
        <div className="flex items-center gap-2">
          <span className="font-mono text-xs font-bold text-terminal-text">{selectedSymbol}</span>
          <span className="text-xs text-terminal-text-muted">옵션 체인</span>
          <DataStatusBadge status="unavailable" />
        </div>
      </div>

      {/* Controls */}
      <div className="flex items-center gap-2 mb-2">
        {/* Expiration selector */}
        <div className="flex items-center gap-1">
          <span className="text-xxs text-terminal-text-dim">만기일:</span>
          {expirations.length > 0 ? (
            <select
              value={selectedExpiration}
              onChange={(e) => setSelectedExpiration(e.target.value)}
              className="input-terminal text-xxs"
            >
              {expirations.map((exp) => (
                <option key={exp} value={exp}>{exp}</option>
              ))}
            </select>
          ) : (
            <span className="text-xxs text-terminal-text-dim">---</span>
          )}
        </div>

        {/* View mode */}
        <div className="flex items-center gap-1 ml-auto">
          <button
            onClick={() => setViewMode('all')}
            className={`px-1.5 py-0.5 text-xxs rounded-sm ${
              viewMode === 'all' ? 'bg-terminal-blue text-white' : 'text-terminal-text-dim'
            }`}
          >
            전체
          </button>
          <button
            onClick={() => setViewMode('calls')}
            className={`px-1.5 py-0.5 text-xxs rounded-sm ${
              viewMode === 'calls' ? 'bg-terminal-green/20 text-terminal-green' : 'text-terminal-text-dim'
            }`}
          >
            콜
          </button>
          <button
            onClick={() => setViewMode('puts')}
            className={`px-1.5 py-0.5 text-xxs rounded-sm ${
              viewMode === 'puts' ? 'bg-terminal-red/20 text-terminal-red' : 'text-terminal-text-dim'
            }`}
          >
            풋
          </button>
        </div>
      </div>

      {/* Options Chain Table */}
      {calls.length === 0 && puts.length === 0 ? (
        <EmptyState
          title="옵션 데이터 없음"
          description="API 연결 후 옵션 체인 데이터가 표시됩니다. 행사가, 그릭스, 거래량, 미결제약정 포함."
          icon="data"
        />
      ) : (
        <div className="flex-1 overflow-auto">
          <table className="terminal-table">
            <thead>
              <tr>
                {(viewMode === 'all' || viewMode === 'calls') && (
                  <>
                    <th>IV</th>
                    <th>델타</th>
                    <th>매도</th>
                    <th>매수</th>
                    <th>OI</th>
                  </>
                )}
                <th className="text-center bg-terminal-bg-tertiary">행사가</th>
                {(viewMode === 'all' || viewMode === 'puts') && (
                  <>
                    <th>매도</th>
                    <th>매수</th>
                    <th>델타</th>
                    <th>IV</th>
                    <th>OI</th>
                  </>
                )}
              </tr>
            </thead>
            <tbody>
              {calls.map((call, idx) => {
                const put = puts[idx];
                return (
                  <tr key={call.strike}>
                    {(viewMode === 'all' || viewMode === 'calls') && (
                      <>
                        <td>{(call.impliedVolatility * 100).toFixed(1)}%</td>
                        <td>{call.delta.toFixed(3)}</td>
                        <td>{formatNumber(call.bid)}</td>
                        <td>{formatNumber(call.ask)}</td>
                        <td>{call.openInterest}</td>
                      </>
                    )}
                    <td className="text-center font-bold bg-terminal-bg-tertiary/50">
                      {formatNumber(call.strike)}
                    </td>
                    {(viewMode === 'all' || viewMode === 'puts') && put && (
                      <>
                        <td>{formatNumber(put.bid)}</td>
                        <td>{formatNumber(put.ask)}</td>
                        <td>{put.delta.toFixed(3)}</td>
                        <td>{(put.impliedVolatility * 100).toFixed(1)}%</td>
                        <td>{put.openInterest}</td>
                      </>
                    )}
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
