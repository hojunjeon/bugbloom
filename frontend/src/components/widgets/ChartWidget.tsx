'use client';

import React, { useState, useRef, useEffect } from 'react';
import { useMarketStore } from '@/stores/market';
import { ChartPeriod, ChartInterval, ChartIndicator } from '@/types';
import DataStatusBadge from '@/components/common/DataStatusBadge';
import EmptyState from '@/components/common/EmptyState';

const periods: { value: ChartPeriod; label: string }[] = [
  { value: '1M', label: '1M' },
  { value: '3M', label: '3M' },
  { value: '6M', label: '6M' },
  { value: '1Y', label: '1Y' },
  { value: '2Y', label: '2Y' },
  { value: '5Y', label: '5Y' },
  { value: '10Y', label: '10Y' },
];

const intervals: { value: ChartInterval; label: string }[] = [
  { value: '1D', label: '일' },
  { value: '1W', label: '주' },
  { value: '1M', label: '월' },
];

const indicators: { value: ChartIndicator; label: string }[] = [
  { value: 'MA5', label: 'MA5' },
  { value: 'MA20', label: 'MA20' },
  { value: 'MA60', label: 'MA60' },
  { value: 'MA120', label: 'MA120' },
  { value: 'BB', label: 'BB' },
  { value: 'RSI', label: 'RSI' },
  { value: 'MACD', label: 'MACD' },
];

export default function ChartWidget() {
  const { selectedSymbol } = useMarketStore();
  const chartContainerRef = useRef<HTMLDivElement>(null);
  const [selectedPeriod, setSelectedPeriod] = useState<ChartPeriod>('1Y');
  const [selectedInterval, setSelectedInterval] = useState<ChartInterval>('1D');
  const [selectedIndicators, setSelectedIndicators] = useState<ChartIndicator[]>(['MA20', 'MA60']);
  const [isFullscreen, setIsFullscreen] = useState(false);
  const [hasData, setHasData] = useState(false);

  const toggleIndicator = (indicator: ChartIndicator) => {
    setSelectedIndicators((prev) =>
      prev.includes(indicator)
        ? prev.filter((i) => i !== indicator)
        : [...prev, indicator]
    );
  };

  // Chart initialization placeholder - lightweight-charts would be initialized here
  useEffect(() => {
    // In production, this would initialize TradingView lightweight-charts
    // and render candlestick data with the selected indicators
    setHasData(false);
  }, [selectedSymbol, selectedPeriod, selectedInterval]);

  return (
    <div className={`h-full flex flex-col ${isFullscreen ? 'fixed inset-0 z-50 bg-terminal-bg p-4' : ''}`}>
      {/* Chart Toolbar */}
      <div className="flex items-center justify-between mb-2 flex-wrap gap-1">
        <div className="flex items-center gap-2">
          <span className="font-mono text-xs font-bold text-terminal-blue">{selectedSymbol}</span>
          <DataStatusBadge status="unavailable" size="xs" />
        </div>

        <div className="flex items-center gap-1">
          {/* Fullscreen toggle */}
          <button
            onClick={() => setIsFullscreen(!isFullscreen)}
            className="p-1 text-terminal-text-dim hover:text-terminal-text transition-colors"
            title={isFullscreen ? '축소' : '전체화면'}
          >
            <svg className="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              {isFullscreen ? (
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
              ) : (
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 8V4m0 0h4M4 4l5 5m11-1V4m0 0h-4m4 0l-5 5M4 16v4m0 0h4m-4 0l5-5m11 5l-5-5m5 5v-4m0 4h-4" />
              )}
            </svg>
          </button>
        </div>
      </div>

      {/* Period Selector */}
      <div className="flex items-center gap-1 mb-1">
        <span className="text-xxs text-terminal-text-dim mr-1">기간:</span>
        {periods.map((p) => (
          <button
            key={p.value}
            onClick={() => setSelectedPeriod(p.value)}
            className={`px-1.5 py-0.5 text-xxs rounded-sm transition-colors ${
              selectedPeriod === p.value
                ? 'bg-terminal-blue text-white'
                : 'text-terminal-text-muted hover:text-terminal-text hover:bg-terminal-bg-tertiary'
            }`}
          >
            {p.label}
          </button>
        ))}
        <span className="text-terminal-border mx-1">|</span>
        <span className="text-xxs text-terminal-text-dim mr-1">간격:</span>
        {intervals.map((i) => (
          <button
            key={i.value}
            onClick={() => setSelectedInterval(i.value)}
            className={`px-1.5 py-0.5 text-xxs rounded-sm transition-colors ${
              selectedInterval === i.value
                ? 'bg-terminal-blue text-white'
                : 'text-terminal-text-muted hover:text-terminal-text hover:bg-terminal-bg-tertiary'
            }`}
          >
            {i.label}
          </button>
        ))}
      </div>

      {/* Indicators */}
      <div className="flex items-center gap-1 mb-2">
        <span className="text-xxs text-terminal-text-dim mr-1">지표:</span>
        {indicators.map((ind) => (
          <button
            key={ind.value}
            onClick={() => toggleIndicator(ind.value)}
            className={`px-1.5 py-0.5 text-xxs rounded-sm transition-colors ${
              selectedIndicators.includes(ind.value)
                ? 'bg-terminal-bg-tertiary text-terminal-text border border-terminal-blue/50'
                : 'text-terminal-text-dim hover:text-terminal-text hover:bg-terminal-bg-tertiary border border-transparent'
            }`}
          >
            {ind.label}
          </button>
        ))}
      </div>

      {/* Chart Area */}
      <div ref={chartContainerRef} className="flex-1 min-h-[200px] relative">
        {!hasData ? (
          <div className="absolute inset-0 flex items-center justify-center">
            <EmptyState
              title="차트 데이터 없음"
              description="API 연결 후 캔들스틱 차트가 표시됩니다. lightweight-charts (TradingView) 사용."
              icon="chart"
            />
          </div>
        ) : (
          <div className="w-full h-full bg-terminal-bg rounded-sm border border-terminal-border" />
        )}
      </div>

      {/* Active Indicators Display */}
      {selectedIndicators.length > 0 && (
        <div className="flex items-center gap-2 mt-1 pt-1 border-t border-terminal-border/50">
          <span className="text-xxs text-terminal-text-dim">활성 지표:</span>
          {selectedIndicators.map((ind) => (
            <span key={ind} className="text-xxs font-mono text-terminal-blue">
              {ind}
            </span>
          ))}
        </div>
      )}
    </div>
  );
}
