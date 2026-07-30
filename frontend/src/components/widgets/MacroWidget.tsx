'use client';

import React from 'react';
import { MacroData } from '@/types';
import DataStatusBadge from '@/components/common/DataStatusBadge';
import EmptyState from '@/components/common/EmptyState';
import { formatNumber, formatPercent, getPriceColorClass } from '@/lib/utils';

export default function MacroWidget() {
  // Placeholder - no real data yet
  const macroData: MacroData | null = null;

  if (!macroData) {
    return (
      <div className="h-full flex flex-col">
        <div className="flex items-center justify-between mb-2">
          <span className="text-xs font-medium text-terminal-text-muted">매크로 데이터</span>
          <DataStatusBadge status="unavailable" />
        </div>
        <EmptyState
          title="매크로 데이터 없음"
          description="API 연결 후 금리, 환율 (USD/KRW), 원자재 (금, 원유) 데이터가 표시됩니다."
          icon="data"
        />

        {/* Placeholder structure */}
        <div className="mt-auto space-y-2">
          <div className="p-2 bg-terminal-bg rounded-sm border border-terminal-border/50">
            <span className="text-xxs text-terminal-text-dim block mb-1">금리</span>
            <div className="grid grid-cols-3 gap-2 text-xxs">
              <div>
                <span className="text-terminal-text-dim">미국 (Fed)</span>
                <span className="block font-mono text-terminal-text">---</span>
              </div>
              <div>
                <span className="text-terminal-text-dim">한국 (BOK)</span>
                <span className="block font-mono text-terminal-text">---</span>
              </div>
              <div>
                <span className="text-terminal-text-dim">유럽 (ECB)</span>
                <span className="block font-mono text-terminal-text">---</span>
              </div>
            </div>
          </div>

          <div className="p-2 bg-terminal-bg rounded-sm border border-terminal-border/50">
            <span className="text-xxs text-terminal-text-dim block mb-1">환율</span>
            <div className="grid grid-cols-2 gap-2 text-xxs">
              <div>
                <span className="text-terminal-text-dim">USD/KRW</span>
                <span className="block font-mono text-terminal-text">---</span>
              </div>
              <div>
                <span className="text-terminal-text-dim">EUR/USD</span>
                <span className="block font-mono text-terminal-text">---</span>
              </div>
            </div>
          </div>

          <div className="p-2 bg-terminal-bg rounded-sm border border-terminal-border/50">
            <span className="text-xxs text-terminal-text-dim block mb-1">원자재</span>
            <div className="grid grid-cols-2 gap-2 text-xxs">
              <div>
                <span className="text-terminal-text-dim">금 (Gold)</span>
                <span className="block font-mono text-terminal-text">---</span>
              </div>
              <div>
                <span className="text-terminal-text-dim">원유 (WTI)</span>
                <span className="block font-mono text-terminal-text">---</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="h-full flex flex-col">
      <div className="flex items-center justify-between mb-2">
        <span className="text-xs font-medium text-terminal-text-muted">매크로 데이터</span>
        <DataStatusBadge status={macroData.dataStatus} />
      </div>

      <div className="flex-1 space-y-2 overflow-y-auto">
        {/* Interest Rates */}
        <div className="p-2 bg-terminal-bg rounded-sm border border-terminal-border/50">
          <span className="text-xxs text-terminal-text-dim block mb-1">금리</span>
          <div className="grid grid-cols-3 gap-2 text-xxs">
            <div>
              <span className="text-terminal-text-dim">미국 (Fed)</span>
              <span className="block font-mono text-terminal-text">{macroData.interestRates.fed}%</span>
            </div>
            <div>
              <span className="text-terminal-text-dim">한국 (BOK)</span>
              <span className="block font-mono text-terminal-text">{macroData.interestRates.bok}%</span>
            </div>
            <div>
              <span className="text-terminal-text-dim">유럽 (ECB)</span>
              <span className="block font-mono text-terminal-text">{macroData.interestRates.ecb}%</span>
            </div>
          </div>
        </div>

        {/* Forex */}
        <div className="p-2 bg-terminal-bg rounded-sm border border-terminal-border/50">
          <span className="text-xxs text-terminal-text-dim block mb-1">환율</span>
          <div className="space-y-1">
            {macroData.forex.map((rate) => (
              <div key={rate.pair} className="flex items-center justify-between text-xxs">
                <span className="text-terminal-text-muted">{rate.pair}</span>
                <div className="flex items-center gap-2">
                  <span className="font-mono text-terminal-text">{formatNumber(rate.rate)}</span>
                  <span className={`font-mono ${getPriceColorClass(rate.change)}`}>
                    {formatPercent(rate.changePercent)}
                  </span>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Commodities */}
        <div className="p-2 bg-terminal-bg rounded-sm border border-terminal-border/50">
          <span className="text-xxs text-terminal-text-dim block mb-1">원자재</span>
          <div className="space-y-1">
            {macroData.commodities.map((commodity) => (
              <div key={commodity.name} className="flex items-center justify-between text-xxs">
                <span className="text-terminal-text-muted">{commodity.nameKr}</span>
                <div className="flex items-center gap-2">
                  <span className="font-mono text-terminal-text">
                    {formatNumber(commodity.price)} {commodity.unit}
                  </span>
                  <span className={`font-mono ${getPriceColorClass(commodity.change)}`}>
                    {formatPercent(commodity.changePercent)}
                  </span>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
