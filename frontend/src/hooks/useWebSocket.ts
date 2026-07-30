'use client';

import { useEffect, useCallback } from 'react';
import { wsClient } from '@/lib/websocket';
import { useMarketStore } from '@/stores/market';
import { useAuthStore } from '@/stores/auth';

export function useWebSocket() {
  const { setConnectionStatus, updateQuotePrice } = useMarketStore();
  const { tokens } = useAuthStore();

  useEffect(() => {
    // Connect WebSocket
    setConnectionStatus('connecting');
    wsClient.connect(tokens?.accessToken);

    const unsubConnect = wsClient.onConnect(() => {
      setConnectionStatus('connected');
    });

    const unsubDisconnect = wsClient.onDisconnect(() => {
      setConnectionStatus('disconnected');
    });

    // Handle price updates
    const unsubPrice = wsClient.on('price_update', (data: unknown) => {
      const update = data as { symbol: string; price: number; change: number; changePercent: number };
      if (update.symbol) {
        updateQuotePrice(update.symbol, update.price, update.change, update.changePercent);
      }
    });

    return () => {
      unsubConnect();
      unsubDisconnect();
      unsubPrice();
      wsClient.disconnect();
    };
  }, [tokens?.accessToken, setConnectionStatus, updateQuotePrice]);

  const subscribe = useCallback((symbol: string) => {
    wsClient.subscribe(symbol);
  }, []);

  const unsubscribe = useCallback((symbol: string) => {
    wsClient.unsubscribe(symbol);
  }, []);

  return {
    subscribe,
    unsubscribe,
    isConnected: wsClient.getConnectionStatus(),
  };
}
