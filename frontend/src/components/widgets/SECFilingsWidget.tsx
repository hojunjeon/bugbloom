'use client';

import React from 'react';
import { useMarketStore } from '@/stores/market';
import { SECFiling } from '@/types';
import DataStatusBadge from '@/components/common/DataStatusBadge';
import EmptyState from '@/components/common/EmptyState';
import { formatDate } from '@/lib/utils';

// Placeholder data
const placeholderFilings: SECFiling[] = [];

export default function SECFilingsWidget() {
  const { selectedSymbol } = useMarketStore();
  const filings = placeholderFilings;

  const filingTypeColors: Record<string, string> = {
    '10-K': 'bg-terminal-blue/10 text-terminal-blue border-terminal-blue/30',
    '10-Q': 'bg-terminal-green/10 text-terminal-green border-terminal-green/30',
    '8-K': 'bg-terminal-yellow/10 text-terminal-yellow border-terminal-yellow/30',
    '13-F': 'bg-terminal-orange/10 text-terminal-orange border-terminal-orange/30',
    'S-1': 'bg-terminal-red/10 text-terminal-red border-terminal-red/30',
    'DEF 14A': 'bg-terminal-text-muted/10 text-terminal-text-muted border-terminal-border',
  };

  return (
    <div className="h-full flex flex-col">
      {/* Header */}
      <div className="flex items-center justify-between mb-2">
        <div className="flex items-center gap-2">
          <span className="font-mono text-xs font-bold text-terminal-text">{selectedSymbol}</span>
          <span className="text-xs text-terminal-text-muted">SEC 공시</span>
          <DataStatusBadge status="unavailable" />
        </div>
      </div>

      {/* Filings List */}
      {filings.length === 0 ? (
        <EmptyState
          title="공시 데이터 없음"
          description="API 연결 후 SEC 공시 (10-K, 10-Q, 8-K 등) 목록이 표시됩니다."
          icon="data"
        />
      ) : (
        <div className="flex-1 overflow-y-auto space-y-1">
          {filings.map((filing) => (
            <div
              key={filing.id}
              className="p-2 border border-terminal-border/50 rounded-sm hover:bg-terminal-bg-tertiary/50 transition-colors"
            >
              <div className="flex items-center gap-2 mb-1">
                <span
                  className={`text-xxs px-1.5 py-0.5 rounded border font-medium ${
                    filingTypeColors[filing.type] || filingTypeColors['DEF 14A']
                  }`}
                >
                  {filing.type}
                </span>
                <span className="text-xxs text-terminal-text-dim">
                  {formatDate(filing.filedDate)}
                </span>
              </div>
              <h4 className="text-xs text-terminal-text leading-tight">{filing.title}</h4>
              {filing.summaryKr && (
                <p className="text-xxs text-terminal-text-muted mt-1">{filing.summaryKr}</p>
              )}
              <a
                href={filing.url}
                target="_blank"
                rel="noopener noreferrer"
                className="inline-block mt-1 text-xxs text-terminal-blue hover:underline"
              >
                원문 보기 →
              </a>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
