'use client';

import React, { useCallback, useMemo } from 'react';
import { Responsive, WidthProvider, Layout } from 'react-grid-layout';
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

const ResponsiveGridLayout = WidthProvider(Responsive);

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
    (newLayout: Layout[]) => {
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

  const layouts = useMemo(() => {
    const lg: Layout[] = currentLayout.panels.map((panel) => ({
      i: panel.i,
      x: panel.x,
      y: panel.y,
      w: panel.w,
      h: panel.h,
      minW: panel.minW || 2,
      minH: panel.minH || 2,
      maxW: panel.maxW,
      maxH: panel.maxH,
    }));
    return { lg, md: lg, sm: lg };
  }, [currentLayout.panels]);

  return (
    <div className="flex-1 overflow-auto p-2" style={{ minHeight: 'calc(100vh - 120px)' }}>
      <ResponsiveGridLayout
        className="layout"
        layouts={layouts}
        breakpoints={{ lg: 1200, md: 996, sm: 768 }}
        cols={{ lg: 12, md: 12, sm: 6 }}
        rowHeight={80}
        onLayoutChange={(layout: Layout[]) => handleLayoutChange(layout)}
        isDraggable={true}
        isResizable={true}
        draggableHandle=".drag-handle"
        margin={[8, 8]}
        containerPadding={[0, 0]}
      >
        {currentLayout.panels.map((panel) => {
          const WidgetComponent = widgetComponents[panel.widget];
          const title = widgetTitles[panel.widget];

          return (
            <div key={panel.i} className="terminal-panel overflow-hidden">
              <ResizablePanel title={title} panelId={panel.i}>
                <WidgetComponent />
              </ResizablePanel>
            </div>
          );
        })}
      </ResponsiveGridLayout>
    </div>
  );
}
