'use client';

import React, { useState, ReactNode } from 'react';

interface ResizablePanelProps {
  title: string;
  panelId: string;
  children: ReactNode;
}

export default function ResizablePanel({ title, panelId, children }: ResizablePanelProps) {
  const [isCollapsed, setIsCollapsed] = useState(false);

  return (
    <div className="flex flex-col h-full">
      {/* Panel Header - Drag Handle */}
      <div className="terminal-panel-header cursor-move drag-handle" data-drag-handle={panelId}>
        <div className="flex items-center gap-2">
          {/* Drag indicator */}
          <span className="text-terminal-text-dim">
            <svg className="w-3 h-3" fill="currentColor" viewBox="0 0 24 24">
              <circle cx="5" cy="5" r="2" />
              <circle cx="12" cy="5" r="2" />
              <circle cx="5" cy="12" r="2" />
              <circle cx="12" cy="12" r="2" />
              <circle cx="5" cy="19" r="2" />
              <circle cx="12" cy="19" r="2" />
            </svg>
          </span>
          <span className="text-xs font-medium text-terminal-text-muted uppercase tracking-wider">
            {title}
          </span>
        </div>

        <div className="flex items-center gap-1">
          {/* Collapse/Expand button */}
          <button
            onClick={() => setIsCollapsed(!isCollapsed)}
            className="p-0.5 text-terminal-text-dim hover:text-terminal-text transition-colors"
            title={isCollapsed ? '펼치기' : '접기'}
          >
            <svg
              className={`w-3 h-3 transition-transform ${isCollapsed ? 'rotate-180' : ''}`}
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
            </svg>
          </button>
        </div>
      </div>

      {/* Panel Content */}
      {!isCollapsed && (
        <div className="flex-1 overflow-auto p-2">{children}</div>
      )}
    </div>
  );
}
