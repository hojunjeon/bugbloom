'use client';

import React, { useState } from 'react';
import { useSettingsStore } from '@/stores/settings';
import { useMarketStore } from '@/stores/market';
import { AIMessage } from '@/types';
import { aiApi } from '@/lib/api';
import DataStatusBadge from '@/components/common/DataStatusBadge';

interface AIChatResponse {
  response: string;
  conversation_id: string;
  source: string;
}

export default function AIWidget() {
  const { settings } = useSettingsStore();
  const { selectedSymbol } = useMarketStore();
  const [messages, setMessages] = useState<AIMessage[]>([
    {
      id: 'system-1',
      role: 'system',
      content: 'AI 분석 도우미에 오신 것을 환영합니다. 종목 분석, 시장 동향, 포트폴리오 조언을 도와드립니다.',
      timestamp: new Date().toISOString(),
    },
  ]);
  const [inputValue, setInputValue] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [conversationId, setConversationId] = useState<string | undefined>(undefined);

  const hasApiKey = !!settings.apiKeys.openai;

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!inputValue.trim() || isLoading) return;

    const userMessage: AIMessage = {
      id: `user-${Date.now()}`,
      role: 'user',
      content: inputValue,
      timestamp: new Date().toISOString(),
    };

    setMessages((prev) => [...prev, userMessage]);
    const messageText = inputValue;
    setInputValue('');
    setIsLoading(true);

    try {
      // Call the backend AI chat endpoint
      const response = await aiApi.chat(messageText, conversationId) as AIChatResponse;

      const assistantMessage: AIMessage = {
        id: `assistant-${Date.now()}`,
        role: 'assistant',
        content: response.response,
        timestamp: new Date().toISOString(),
      };
      setMessages((prev) => [...prev, assistantMessage]);

      // Track conversation ID for multi-turn conversations
      if (response.conversation_id) {
        setConversationId(response.conversation_id);
      }
    } catch {
      // Fallback if API call fails
      const errorMessage: AIMessage = {
        id: `assistant-${Date.now()}`,
        role: 'assistant',
        content: '서버 연결에 실패했습니다. 잠시 후 다시 시도해주세요.',
        timestamp: new Date().toISOString(),
      };
      setMessages((prev) => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="h-full flex flex-col">
      {/* Header */}
      <div className="flex items-center justify-between mb-2">
        <div className="flex items-center gap-2">
          <span className="text-xs font-medium text-terminal-text-muted">AI 분석 도우미</span>
          <DataStatusBadge status={hasApiKey ? 'delayed' : 'api_key_required'} />
        </div>
        <span className="text-xxs text-terminal-text-dim">{settings.aiModel}</span>
      </div>

      {/* API Key Info */}
      {!hasApiKey && (
        <div className="bg-terminal-orange/10 border border-terminal-orange/30 rounded-sm px-2 py-1.5 mb-2">
          <span className="text-xxs text-terminal-orange">
            Gemini API 키 미설정 - 규칙 기반 한국어 분석 모드로 동작합니다. 설정에서 API 키를 입력하면 고급 AI 분석을 이용할 수 있습니다.
          </span>
        </div>
      )}

      {/* Messages */}
      <div className="flex-1 overflow-y-auto space-y-2 mb-2">
        {messages.map((msg) => (
          <div
            key={msg.id}
            className={`p-2 rounded-sm text-xs ${
              msg.role === 'user'
                ? 'bg-terminal-blue/10 border border-terminal-blue/20 ml-4'
                : msg.role === 'system'
                ? 'bg-terminal-bg-tertiary border border-terminal-border text-terminal-text-muted'
                : 'bg-terminal-bg border border-terminal-border mr-4'
            }`}
          >
            <div className="flex items-center gap-1 mb-1">
              <span className="text-xxs font-medium text-terminal-text-dim">
                {msg.role === 'user' ? '나' : msg.role === 'system' ? '시스템' : 'AI'}
              </span>
            </div>
            <p className="text-terminal-text whitespace-pre-wrap leading-relaxed">{msg.content}</p>
          </div>
        ))}

        {isLoading && (
          <div className="p-2 bg-terminal-bg border border-terminal-border rounded-sm mr-4">
            <span className="text-xs text-terminal-text-muted animate-pulse">분석 중...</span>
          </div>
        )}
      </div>

      {/* Input */}
      <form onSubmit={handleSubmit} className="flex gap-2">
        <input
          type="text"
          value={inputValue}
          onChange={(e) => setInputValue(e.target.value)}
          placeholder="질문을 입력하세요 (예: AAPL 분석해줘)"
          className="input-terminal flex-1"
          disabled={isLoading}
        />
        <button
          type="submit"
          disabled={isLoading || !inputValue.trim()}
          className="btn-terminal-primary disabled:opacity-50"
        >
          전송
        </button>
      </form>
    </div>
  );
}
