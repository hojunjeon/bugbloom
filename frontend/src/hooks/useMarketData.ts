'use client';

import { useEffect, useCallback } from 'react';
import { useMarketStore } from '@/stores/market';
import { marketApi } from '@/lib/api';
import { MarketQuote, DataStatus } from '@/types';

export function useMarketData(symbol: string) {
  const { quotes, setQuote } = useMarketStore();
  const quote = quotes[symbol];

  const fetchQuote = useCallback(async () => {
    try {
      const data = await marketApi.getQuote(symbol);
      if (data) {
        setQuote(symbol, data as MarketQuote);
      }
    } catch (error) {
      // Set unavailable status on error
      setQuote(symbol, {
        symbol,
        name: symbol,
        price: 0,
        change: 0,
        changePercent: 0,
        volume: 0,
        high: 0,
        low: 0,
        open: 0,
        previousClose: 0,
        timestamp: new Date().toISOString(),
        dataStatus: 'unavailable' as DataStatus,
      });
    }
  }, [symbol, setQuote]);

  useEffect(() => {
    fetchQuote();
    // Poll every 30 seconds
    const interval = setInterval(fetchQuote, 30000);
    return () => clearInterval(interval);
  }, [fetchQuote]);

  return {
    quote,
    refetch: fetchQuote,
    isLoading: !quote,
  };
}

export function useIndices() {
  const { indices, setIndices } = useMarketStore();

  const fetchIndices = useCallback(async () => {
    try {
      const data = await marketApi.getIndices();
      if (data && Array.isArray(data)) {
        setIndices(data as typeof indices);
      }
    } catch {
      // Keep default unavailable indices
    }
  }, [setIndices]);

  useEffect(() => {
    fetchIndices();
    const interval = setInterval(fetchIndices, 60000);
    return () => clearInterval(interval);
  }, [fetchIndices]);

  return { indices };
}
