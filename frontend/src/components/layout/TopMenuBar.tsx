'use client';

import React, { useState } from 'react';
import { useAuthStore } from '@/stores/auth';
import { useSettingsStore } from '@/stores/settings';
import { useMarketStore } from '@/stores/market';

export default function TopMenuBar() {
  const [commandInput, setCommandInput] = useState('');
  const [showLoginModal, setShowLoginModal] = useState(false);
  const { isAuthenticated, user, logout } = useAuthStore();
  const { openSettingsModal, settings } = useSettingsStore();
  const { setSelectedSymbol } = useMarketStore();

  const handleCommand = (e: React.KeyboardEvent<HTMLInputElement>) => {
    if (e.key === 'Enter' && commandInput.trim()) {
      const symbol = commandInput.trim().toUpperCase();
      setSelectedSymbol(symbol);
      setCommandInput('');
    }
  };

  const menuItems = [
    { id: 'markets', label: '시장', shortcut: 'F1' },
    { id: 'portfolio', label: '포트폴리오', shortcut: 'F2' },
    { id: 'research', label: '리서치', shortcut: 'F3' },
    { id: 'tools', label: '도구', shortcut: 'F4' },
    { id: 'ai', label: 'AI 분석', shortcut: 'F5' },
  ];

  return (
    <header className="flex items-center h-8 bg-terminal-bg border-b border-terminal-border px-2 select-none">
      {/* Logo */}
      <div className="flex items-center mr-4">
        <span className="text-terminal-blue font-bold text-sm tracking-tight">BUGBLOOM</span>
        <span className="text-terminal-text-dim text-xxs ml-1">TERMINAL</span>
      </div>

      {/* Menu Items */}
      <nav className="flex items-center gap-1 mr-4">
        {menuItems.map((item) => (
          <button
            key={item.id}
            className="px-2 py-0.5 text-xs text-terminal-text-muted hover:text-terminal-text hover:bg-terminal-bg-tertiary rounded-sm transition-colors"
            title={item.shortcut}
          >
            {item.label}
          </button>
        ))}
      </nav>

      {/* Command Input */}
      <div className="flex-1 max-w-md mx-4">
        <div className="flex items-center bg-terminal-bg-secondary border border-terminal-border rounded-sm">
          <span className="text-terminal-text-dim text-xs px-2">&gt;</span>
          <input
            type="text"
            value={commandInput}
            onChange={(e) => setCommandInput(e.target.value)}
            onKeyDown={handleCommand}
            placeholder="종목코드 입력 (예: AAPL, TSLA)"
            className="flex-1 bg-transparent text-xs text-terminal-text py-1 pr-2 outline-none placeholder-terminal-text-dim font-mono"
          />
        </div>
      </div>

      {/* Trading Mode Indicator */}
      <div className="flex items-center mr-3">
        {settings.tradingMode === 'live' ? (
          <span className="px-2 py-0.5 text-xxs font-bold bg-terminal-red/20 text-terminal-red border border-terminal-red/50 rounded-sm animate-pulse">
            LIVE
          </span>
        ) : (
          <span className="px-2 py-0.5 text-xxs font-bold bg-terminal-green/20 text-terminal-green border border-terminal-green/50 rounded-sm">
            PAPER
          </span>
        )}
      </div>

      {/* Right Section */}
      <div className="flex items-center gap-2">
        {/* Settings */}
        <button
          onClick={openSettingsModal}
          className="p-1 text-terminal-text-muted hover:text-terminal-text transition-colors"
          title="설정"
        >
          <svg className="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10.325 4.317c.426-1.756 2.924-1.756 3.35 0a1.724 1.724 0 002.573 1.066c1.543-.94 3.31.826 2.37 2.37a1.724 1.724 0 001.066 2.573c1.756.426 1.756 2.924 0 3.35a1.724 1.724 0 00-1.066 2.573c.94 1.543-.826 3.31-2.37 2.37a1.724 1.724 0 00-2.573 1.066c-.426 1.756-2.924 1.756-3.35 0a1.724 1.724 0 00-2.573-1.066c-1.543.94-3.31-.826-2.37-2.37a1.724 1.724 0 00-1.066-2.573c-1.756-.426-1.756-2.924 0-3.35a1.724 1.724 0 001.066-2.573c-.94-1.543.826-3.31 2.37-2.37.996.608 2.296.07 2.572-1.065z" />
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
          </svg>
        </button>

        {/* Auth */}
        {isAuthenticated ? (
          <div className="flex items-center gap-2">
            <span className="text-xxs text-terminal-text-muted">{user?.name}</span>
            <button
              onClick={logout}
              className="text-xxs text-terminal-text-dim hover:text-terminal-red transition-colors"
            >
              로그아웃
            </button>
          </div>
        ) : (
          <button
            onClick={() => setShowLoginModal(true)}
            className="text-xxs text-terminal-blue hover:text-terminal-blue/80 transition-colors"
          >
            로그인
          </button>
        )}
      </div>
    </header>
  );
}
