'use client';

import React, { useState } from 'react';
import { useMarketStore } from '@/stores/market';
import { useSettingsStore } from '@/stores/settings';
import { useAuthStore } from '@/stores/auth';
import { OrderEntry } from '@/types';
import EmptyState from '@/components/common/EmptyState';

export default function OrderWidget() {
  const { selectedSymbol } = useMarketStore();
  const { settings } = useSettingsStore();
  const { isAuthenticated } = useAuthStore();
  const [orderForm, setOrderForm] = useState<OrderEntry>({
    symbol: selectedSymbol,
    side: 'buy',
    type: 'market',
    quantity: 0,
  });
  const [showPreview, setShowPreview] = useState(false);

  const isLiveMode = settings.tradingMode === 'live';

  if (!isAuthenticated) {
    return (
      <EmptyState
        title="로그인이 필요합니다"
        description="주문을 하려면 로그인해주세요."
        icon="data"
      />
    );
  }

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    setShowPreview(true);
  };

  const confirmOrder = () => {
    // Would submit order via API
    setShowPreview(false);
    setOrderForm({ ...orderForm, quantity: 0 });
  };

  return (
    <div className="h-full flex flex-col">
      {/* Trading Mode Warning */}
      {isLiveMode ? (
        <div className="bg-live-warning border rounded-sm px-3 py-2 mb-3">
          <div className="flex items-center gap-2">
            <svg className="w-4 h-4 text-terminal-red shrink-0" fill="currentColor" viewBox="0 0 24 24">
              <path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-2 15l-5-5 1.41-1.41L10 14.17l7.59-7.59L19 8l-9 9z" />
            </svg>
            <div>
              <span className="text-xs font-bold text-terminal-red">실전 거래 모드</span>
              <p className="text-xxs text-terminal-red/80 mt-0.5">
                실제 자금으로 거래됩니다. 주문 전 반드시 확인하세요.
              </p>
            </div>
          </div>
        </div>
      ) : (
        <div className="bg-paper-mode border rounded-sm px-3 py-1.5 mb-3">
          <div className="flex items-center gap-2">
            <span className="text-xs font-medium text-terminal-green">모의 거래 모드</span>
            <span className="text-xxs text-terminal-green/70">가상 자금으로 거래 연습</span>
          </div>
        </div>
      )}

      {/* Order Form */}
      <form onSubmit={handleSubmit} className="flex-1 flex flex-col gap-2">
        {/* Symbol */}
        <div>
          <label className="text-xxs text-terminal-text-dim block mb-0.5">종목</label>
          <input
            type="text"
            value={orderForm.symbol}
            onChange={(e) => setOrderForm({ ...orderForm, symbol: e.target.value.toUpperCase() })}
            className="input-terminal w-full font-mono"
          />
        </div>

        {/* Buy/Sell Toggle */}
        <div className="grid grid-cols-2 gap-1">
          <button
            type="button"
            onClick={() => setOrderForm({ ...orderForm, side: 'buy' })}
            className={`py-1.5 text-xs font-medium rounded-sm transition-colors ${
              orderForm.side === 'buy'
                ? 'bg-terminal-green text-black'
                : 'bg-terminal-bg text-terminal-text-muted border border-terminal-border'
            }`}
          >
            매수
          </button>
          <button
            type="button"
            onClick={() => setOrderForm({ ...orderForm, side: 'sell' })}
            className={`py-1.5 text-xs font-medium rounded-sm transition-colors ${
              orderForm.side === 'sell'
                ? 'bg-terminal-red text-white'
                : 'bg-terminal-bg text-terminal-text-muted border border-terminal-border'
            }`}
          >
            매도
          </button>
        </div>

        {/* Order Type */}
        <div>
          <label className="text-xxs text-terminal-text-dim block mb-0.5">주문 유형</label>
          <select
            value={orderForm.type}
            onChange={(e) => setOrderForm({ ...orderForm, type: e.target.value as 'market' | 'limit' | 'stop' })}
            className="input-terminal w-full"
          >
            <option value="market">시장가 (Market)</option>
            <option value="limit">지정가 (Limit)</option>
            <option value="stop">스톱 (Stop)</option>
          </select>
        </div>

        {/* Quantity */}
        <div>
          <label className="text-xxs text-terminal-text-dim block mb-0.5">수량</label>
          <input
            type="number"
            min="0"
            value={orderForm.quantity || ''}
            onChange={(e) => setOrderForm({ ...orderForm, quantity: parseInt(e.target.value) || 0 })}
            className="input-terminal w-full font-mono"
            placeholder="0"
          />
        </div>

        {/* Price (for limit/stop orders) */}
        {(orderForm.type === 'limit' || orderForm.type === 'stop') && (
          <div>
            <label className="text-xxs text-terminal-text-dim block mb-0.5">
              {orderForm.type === 'limit' ? '지정가' : '스톱가'}
            </label>
            <input
              type="number"
              step="0.01"
              min="0"
              value={orderForm.price || ''}
              onChange={(e) => setOrderForm({ ...orderForm, price: parseFloat(e.target.value) || undefined })}
              className="input-terminal w-full font-mono"
              placeholder="0.00"
            />
          </div>
        )}

        {/* Submit */}
        <button
          type="submit"
          disabled={orderForm.quantity <= 0}
          className={`mt-auto py-2 text-xs font-bold rounded-sm transition-colors disabled:opacity-50 disabled:cursor-not-allowed ${
            orderForm.side === 'buy'
              ? 'bg-terminal-green text-black hover:bg-terminal-green/80'
              : 'bg-terminal-red text-white hover:bg-terminal-red/80'
          }`}
        >
          {orderForm.side === 'buy' ? '매수 주문' : '매도 주문'}
          {isLiveMode && ' (실전)'}
        </button>
      </form>

      {/* Order Preview Modal */}
      {showPreview && (
        <div className="absolute inset-0 bg-black/80 flex items-center justify-center p-4 z-50">
          <div className="bg-terminal-bg-secondary border border-terminal-border rounded-sm p-4 w-full max-w-sm">
            <h3 className="text-sm font-medium text-terminal-text mb-3">주문 확인</h3>

            {isLiveMode && (
              <div className="bg-terminal-red/10 border border-terminal-red/50 rounded-sm p-2 mb-3">
                <span className="text-xs text-terminal-red font-bold">
                  실전 거래 주문입니다. 실제 자금이 사용됩니다.
                </span>
              </div>
            )}

            <div className="space-y-1 text-xs mb-4">
              <div className="flex justify-between">
                <span className="text-terminal-text-muted">종목</span>
                <span className="font-mono text-terminal-text">{orderForm.symbol}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-terminal-text-muted">구분</span>
                <span className={orderForm.side === 'buy' ? 'text-terminal-green' : 'text-terminal-red'}>
                  {orderForm.side === 'buy' ? '매수' : '매도'}
                </span>
              </div>
              <div className="flex justify-between">
                <span className="text-terminal-text-muted">유형</span>
                <span className="text-terminal-text">{orderForm.type}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-terminal-text-muted">수량</span>
                <span className="font-mono text-terminal-text">{orderForm.quantity}</span>
              </div>
              {orderForm.price && (
                <div className="flex justify-between">
                  <span className="text-terminal-text-muted">가격</span>
                  <span className="font-mono text-terminal-text">${orderForm.price}</span>
                </div>
              )}
            </div>

            <div className="flex gap-2">
              <button onClick={() => setShowPreview(false)} className="flex-1 btn-terminal">
                취소
              </button>
              <button onClick={confirmOrder} className="flex-1 btn-terminal-primary">
                주문 확정
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
