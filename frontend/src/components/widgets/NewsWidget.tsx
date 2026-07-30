'use client';

import React, { useState } from 'react';
import { NewsArticle } from '@/types';
import DataStatusBadge from '@/components/common/DataStatusBadge';
import EmptyState from '@/components/common/EmptyState';
import { formatTime } from '@/lib/utils';

// Placeholder news data showing status
const placeholderArticles: NewsArticle[] = [];

export default function NewsWidget() {
  const [expandedId, setExpandedId] = useState<string | null>(null);
  const articles = placeholderArticles;

  const sentimentColors = {
    positive: 'bg-terminal-green/10 text-terminal-green border-terminal-green/30',
    negative: 'bg-terminal-red/10 text-terminal-red border-terminal-red/30',
    neutral: 'bg-terminal-bg-tertiary text-terminal-text-muted border-terminal-border',
  };

  const sentimentLabels = {
    positive: '긍정',
    negative: '부정',
    neutral: '중립',
  };

  const importanceIndicator = {
    high: '●',
    medium: '◐',
    low: '○',
  };

  if (articles.length === 0) {
    return (
      <div className="h-full flex flex-col">
        <div className="flex items-center justify-between mb-2">
          <span className="text-xs font-medium text-terminal-text-muted">최신 뉴스</span>
          <DataStatusBadge status="unavailable" />
        </div>
        <EmptyState
          title="뉴스 데이터 없음"
          description="API 연결 시 실시간 뉴스 피드가 표시됩니다."
          icon="data"
        />
      </div>
    );
  }

  return (
    <div className="h-full flex flex-col">
      {/* Header */}
      <div className="flex items-center justify-between mb-2">
        <span className="text-xs font-medium text-terminal-text-muted">최신 뉴스</span>
        <DataStatusBadge status="delayed" />
      </div>

      {/* News List */}
      <div className="flex-1 overflow-y-auto space-y-1">
        {articles.map((article) => (
          <div
            key={article.id}
            className="p-2 border border-terminal-border/50 rounded-sm hover:bg-terminal-bg-tertiary/50 cursor-pointer transition-colors"
            onClick={() => setExpandedId(expandedId === article.id ? null : article.id)}
          >
            <div className="flex items-start gap-2">
              {/* Importance */}
              <span
                className={`text-xxs shrink-0 mt-0.5 ${
                  article.importance === 'high'
                    ? 'text-terminal-red'
                    : article.importance === 'medium'
                    ? 'text-terminal-yellow'
                    : 'text-terminal-text-dim'
                }`}
              >
                {importanceIndicator[article.importance]}
              </span>

              <div className="flex-1 min-w-0">
                {/* Title */}
                <h4 className="text-xs text-terminal-text leading-tight truncate">
                  {article.title}
                </h4>
                {article.titleKr && (
                  <p className="text-xxs text-terminal-text-muted mt-0.5 truncate">
                    {article.titleKr}
                  </p>
                )}

                {/* Meta */}
                <div className="flex items-center gap-2 mt-1">
                  <span className={`text-xxs px-1 py-0 rounded border ${sentimentColors[article.sentiment]}`}>
                    {sentimentLabels[article.sentiment]}
                  </span>
                  <span className="text-xxs text-terminal-text-dim">{article.source}</span>
                  <span className="text-xxs text-terminal-text-dim">{formatTime(article.publishedAt)}</span>
                </div>

                {/* Related Tickers */}
                {article.relatedTickers.length > 0 && (
                  <div className="flex items-center gap-1 mt-1">
                    {article.relatedTickers.map((ticker) => (
                      <span
                        key={ticker}
                        className="text-xxs font-mono px-1 bg-terminal-blue/10 text-terminal-blue rounded"
                      >
                        {ticker}
                      </span>
                    ))}
                  </div>
                )}

                {/* Expanded Content */}
                {expandedId === article.id && (
                  <div className="mt-2 pt-2 border-t border-terminal-border/50">
                    <p className="text-xs text-terminal-text-muted leading-relaxed">
                      {article.summaryKr || article.summary}
                    </p>
                    <a
                      href={article.url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="inline-block mt-1 text-xxs text-terminal-blue hover:underline"
                    >
                      원문 보기 →
                    </a>
                  </div>
                )}
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
