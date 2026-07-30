'use client';

import React, { useState } from 'react';
import { useSettingsStore } from '@/stores/settings';
import { useLayoutStore } from '@/stores/layout';
import { TradingMode } from '@/types';

export default function SettingsModal() {
  const { settings, updateSettings, setTradingMode, isSettingsModalOpen, closeSettingsModal } = useSettingsStore();
  const { resetLayout } = useLayoutStore();
  const [activeSection, setActiveSection] = useState<string>('general');
  const [showLiveConfirm, setShowLiveConfirm] = useState(false);

  if (!isSettingsModalOpen) return null;

  const sections = [
    { id: 'general', label: '일반' },
    { id: 'api', label: 'API 키' },
    { id: 'trading', label: '거래' },
    { id: 'ai', label: 'AI 모델' },
    { id: 'notifications', label: '알림' },
    { id: 'layout', label: '레이아웃' },
  ];

  const handleTradingModeChange = (mode: TradingMode) => {
    if (mode === 'live') {
      setShowLiveConfirm(true);
    } else {
      setTradingMode(mode);
    }
  };

  const confirmLiveMode = () => {
    setTradingMode('live');
    setShowLiveConfirm(false);
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/70">
      <div className="bg-terminal-bg-secondary border border-terminal-border rounded-sm w-full max-w-2xl max-h-[80vh] flex flex-col">
        {/* Header */}
        <div className="flex items-center justify-between px-4 py-3 border-b border-terminal-border">
          <h2 className="text-sm font-medium text-terminal-text">설정</h2>
          <button
            onClick={closeSettingsModal}
            className="text-terminal-text-dim hover:text-terminal-text transition-colors"
          >
            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
            </svg>
          </button>
        </div>

        <div className="flex flex-1 overflow-hidden">
          {/* Sidebar */}
          <div className="w-36 border-r border-terminal-border bg-terminal-bg py-2">
            {sections.map((section) => (
              <button
                key={section.id}
                onClick={() => setActiveSection(section.id)}
                className={`w-full px-4 py-1.5 text-xs text-left transition-colors ${
                  activeSection === section.id
                    ? 'text-terminal-blue bg-terminal-blue/10 border-l-2 border-terminal-blue'
                    : 'text-terminal-text-muted hover:text-terminal-text border-l-2 border-transparent'
                }`}
              >
                {section.label}
              </button>
            ))}
          </div>

          {/* Content */}
          <div className="flex-1 p-4 overflow-y-auto">
            {activeSection === 'general' && (
              <div className="space-y-4">
                <h3 className="text-xs font-medium text-terminal-text-muted uppercase tracking-wider mb-3">
                  일반 설정
                </h3>
                <div>
                  <label className="text-xs text-terminal-text-muted block mb-1">기본 종목</label>
                  <input
                    type="text"
                    value={settings.defaultSymbol}
                    onChange={(e) => updateSettings({ defaultSymbol: e.target.value.toUpperCase() })}
                    className="input-terminal w-48 font-mono"
                  />
                </div>
              </div>
            )}

            {activeSection === 'api' && (
              <div className="space-y-4">
                <h3 className="text-xs font-medium text-terminal-text-muted uppercase tracking-wider mb-3">
                  API 키 설정
                </h3>

                {/* Security Warning */}
                <div className="bg-terminal-yellow/10 border border-terminal-yellow/30 rounded-sm p-3 mb-4">
                  <div className="flex items-start gap-2">
                    <svg className="w-4 h-4 text-terminal-yellow shrink-0 mt-0.5" fill="currentColor" viewBox="0 0 24 24">
                      <path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-2 15l-5-5 1.41-1.41L10 14.17l7.59-7.59L19 8l-9 9z" />
                    </svg>
                    <div>
                      <span className="text-xs font-medium text-terminal-yellow block">보안 경고</span>
                      <p className="text-xxs text-terminal-yellow/80 mt-0.5">
                        API 키는 암호화되어 서버에 저장됩니다. 절대 타인과 공유하지 마세요.
                        브라우저에 저장되지 않습니다.
                      </p>
                    </div>
                  </div>
                </div>

                <div>
                  <label className="text-xs text-terminal-text-muted block mb-1">Alpha Vantage API Key</label>
                  <input
                    type="password"
                    value={settings.apiKeys.alphaVantage || ''}
                    onChange={(e) =>
                      updateSettings({ apiKeys: { ...settings.apiKeys, alphaVantage: e.target.value } })
                    }
                    className="input-terminal w-full"
                    placeholder="API 키를 입력하세요"
                  />
                  <span className="text-xxs text-terminal-text-dim mt-0.5 block">시장 데이터 조회용</span>
                </div>

                <div>
                  <label className="text-xs text-terminal-text-muted block mb-1">Finnhub API Key</label>
                  <input
                    type="password"
                    value={settings.apiKeys.finnhub || ''}
                    onChange={(e) =>
                      updateSettings({ apiKeys: { ...settings.apiKeys, finnhub: e.target.value } })
                    }
                    className="input-terminal w-full"
                    placeholder="API 키를 입력하세요"
                  />
                  <span className="text-xxs text-terminal-text-dim mt-0.5 block">실시간 시세 및 뉴스용</span>
                </div>

                <div>
                  <label className="text-xs text-terminal-text-muted block mb-1">OpenAI API Key</label>
                  <input
                    type="password"
                    value={settings.apiKeys.openai || ''}
                    onChange={(e) =>
                      updateSettings({ apiKeys: { ...settings.apiKeys, openai: e.target.value } })
                    }
                    className="input-terminal w-full"
                    placeholder="API 키를 입력하세요"
                  />
                  <span className="text-xxs text-terminal-text-dim mt-0.5 block">AI 분석 및 요약용</span>
                </div>

                <div>
                  <label className="text-xs text-terminal-text-muted block mb-1">브로커 API Key</label>
                  <input
                    type="password"
                    value={settings.apiKeys.broker || ''}
                    onChange={(e) =>
                      updateSettings({ apiKeys: { ...settings.apiKeys, broker: e.target.value } })
                    }
                    className="input-terminal w-full"
                    placeholder="API 키를 입력하세요"
                  />
                  <span className="text-xxs text-terminal-text-dim mt-0.5 block">
                    실전 거래 연동용 (Alpaca, Interactive Brokers 등)
                  </span>
                </div>
              </div>
            )}

            {activeSection === 'trading' && (
              <div className="space-y-4">
                <h3 className="text-xs font-medium text-terminal-text-muted uppercase tracking-wider mb-3">
                  거래 설정
                </h3>
                <div>
                  <label className="text-xs text-terminal-text-muted block mb-2">거래 모드</label>
                  <div className="flex gap-2">
                    <button
                      onClick={() => handleTradingModeChange('paper')}
                      className={`px-4 py-2 text-xs rounded-sm border transition-colors ${
                        settings.tradingMode === 'paper'
                          ? 'bg-terminal-green/10 border-terminal-green text-terminal-green'
                          : 'border-terminal-border text-terminal-text-muted'
                      }`}
                    >
                      모의 거래 (Paper)
                    </button>
                    <button
                      onClick={() => handleTradingModeChange('live')}
                      className={`px-4 py-2 text-xs rounded-sm border transition-colors ${
                        settings.tradingMode === 'live'
                          ? 'bg-terminal-red/10 border-terminal-red text-terminal-red'
                          : 'border-terminal-border text-terminal-text-muted'
                      }`}
                    >
                      실전 거래 (Live)
                    </button>
                  </div>

                  {settings.tradingMode === 'live' && (
                    <div className="mt-3 bg-terminal-red/10 border border-terminal-red/30 rounded-sm p-2">
                      <span className="text-xxs text-terminal-red">
                        실전 거래 모드가 활성화되어 있습니다. 실제 자금이 사용됩니다.
                      </span>
                    </div>
                  )}
                </div>
              </div>
            )}

            {activeSection === 'ai' && (
              <div className="space-y-4">
                <h3 className="text-xs font-medium text-terminal-text-muted uppercase tracking-wider mb-3">
                  AI 모델 설정
                </h3>
                <div>
                  <label className="text-xs text-terminal-text-muted block mb-1">AI 모델 선택</label>
                  <select
                    value={settings.aiModel}
                    onChange={(e) => updateSettings({ aiModel: e.target.value })}
                    className="input-terminal w-48"
                  >
                    <option value="gpt-4">GPT-4</option>
                    <option value="gpt-4-turbo">GPT-4 Turbo</option>
                    <option value="gpt-3.5-turbo">GPT-3.5 Turbo</option>
                    <option value="claude-3">Claude 3</option>
                  </select>
                </div>
              </div>
            )}

            {activeSection === 'notifications' && (
              <div className="space-y-4">
                <h3 className="text-xs font-medium text-terminal-text-muted uppercase tracking-wider mb-3">
                  알림 설정
                </h3>
                {[
                  { key: 'priceAlerts', label: '가격 알림' },
                  { key: 'orderFills', label: '주문 체결 알림' },
                  { key: 'newsAlerts', label: '뉴스 알림' },
                  { key: 'portfolioDigest', label: '포트폴리오 요약' },
                ].map((item) => (
                  <div key={item.key} className="flex items-center justify-between">
                    <span className="text-xs text-terminal-text">{item.label}</span>
                    <button
                      onClick={() =>
                        updateSettings({
                          notifications: {
                            ...settings.notifications,
                            [item.key]: !settings.notifications[item.key as keyof typeof settings.notifications],
                          },
                        })
                      }
                      className={`w-9 h-5 rounded-full transition-colors relative ${
                        settings.notifications[item.key as keyof typeof settings.notifications]
                          ? 'bg-terminal-blue'
                          : 'bg-terminal-border'
                      }`}
                    >
                      <span
                        className={`absolute top-0.5 w-4 h-4 bg-white rounded-full transition-transform ${
                          settings.notifications[item.key as keyof typeof settings.notifications]
                            ? 'translate-x-4'
                            : 'translate-x-0.5'
                        }`}
                      />
                    </button>
                  </div>
                ))}
              </div>
            )}

            {activeSection === 'layout' && (
              <div className="space-y-4">
                <h3 className="text-xs font-medium text-terminal-text-muted uppercase tracking-wider mb-3">
                  레이아웃 설정
                </h3>
                <button onClick={resetLayout} className="btn-terminal">
                  기본 레이아웃으로 초기화
                </button>
                <p className="text-xxs text-terminal-text-dim">
                  패널 위치와 크기를 기본 설정으로 복원합니다.
                </p>
              </div>
            )}
          </div>
        </div>

        {/* Live Mode Confirmation Dialog */}
        {showLiveConfirm && (
          <div className="absolute inset-0 flex items-center justify-center bg-black/50 rounded-sm">
            <div className="bg-terminal-bg-secondary border border-terminal-red/50 rounded-sm p-6 max-w-sm">
              <h3 className="text-sm font-bold text-terminal-red mb-2">실전 거래 모드 전환</h3>
              <p className="text-xs text-terminal-text mb-4">
                실전 거래 모드를 활성화하면 실제 자금으로 거래됩니다.
                브로커 API 키가 설정되어 있어야 합니다.
                이 작업은 신중하게 결정해주세요.
              </p>
              <div className="flex gap-2">
                <button onClick={() => setShowLiveConfirm(false)} className="flex-1 btn-terminal">
                  취소
                </button>
                <button onClick={confirmLiveMode} className="flex-1 btn-terminal-danger">
                  실전 모드 활성화
                </button>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
