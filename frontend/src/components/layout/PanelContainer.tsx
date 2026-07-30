'use client';

import React, { useCallback } from 'react';
import { useLayoutStore } from '@/stores/layout';
import { PanelConfig, WidgetType } from '@/types';
import ResizablePanel from './ResizablePanel';
import QuoteWidget from '@/components/widgets/QuoteWidget';
import ChartWidget from '@/components/widgets/ChartWidget';
import NewsWidget from '@/components/widgets/NewsWidget';
import PortfolioWidget from '@/components/widgets/PortfolioWidget';
import OrderWidget from '@/components/widgets/OrderWidget';
import WatchlistWidget from '@/components/widgets/WatchlistWidget';
import OptionsWidget from '@/components/widgets/OptionsWidget';
import AIWidget from '@/components/widgets/AIWidget';
import SECFilingsWidget from '@/components/widgets/SECFilingsWidget';
import MacroWidget from '@/components/widgets/MacroWidget';

const widgetComponents: Record<WidgetType, React.ComponentType> = {
  quote: QuoteWidget,
  chart: ChartWidget,
  news: NewsWidget,
  portfolio: PortfolioWidget,
  order: OrderWidget,
  watchlist: WatchlistWidget,
  options: OptionsWidget,
  ai: AIWidget,
  sec_filings: SECFilingsWidget,
  macro: MacroWidget,
};

const widgetTitles: Record<WidgetType, string> = {
  quote: '시세',
  chart: '차트',
  news: '뉴스',
  portfolio: '포트폴리오',
  order: '주문',
  watchlist: '관심종목',
  options: '옵션',
  ai: 'AI 분석',
  sec_filings: 'SEC 공시',
  macro: '매크로',
};

export default function PanelContainer() {
  const { currentLayout, updatePanels } = useLayoutStore();

  const handleLayoutChange = useCallback(
    (newLayout: Array<{ i: string; x: number; y: number; w: number; h: number }>) => {
      const updatedPanels = currentLayout.panels.map((panel) => {
        const layoutItem = newLayout.find((l) => l.i === panel.i);
        if (layoutItem) {
          return { ...panel, x: layoutItem.x, y: layoutItem.y, w: layoutItem.w, h: layoutItem.h };
        }
        return panel;
      });
      updatePanels(updatedPanels);
    },
    [currentLayout.panels, updatePanels]
  );

  return (
    <div className="flex-1 overflow-auto p-2">
      <div
        className="grid grid-cols-12 gap-2 auto-rows-[80px]"
        style={{ minHeight: 'calc(100vh - 120px)' }}
      >
        {currentLayout.panels.map((panel) => {
          const WidgetComponent = widgetComponents[panel.widget];
          const title = widgetTitles[panel.widget];

          return (
            <div
              key={panel.i}
              className="terminal-panel overflow-hidden"
              style={{
                gridColumn: `span ${panel.w}`,
                gridRow: `span ${panel.h}`,
              }}
            >
              <ResizablePanel title={title} panelId={panel.i}>
                <WidgetComponent />
              </ResizablePanel>
            </div>
          );
        })}
      </div>
    </div>
  );
}
