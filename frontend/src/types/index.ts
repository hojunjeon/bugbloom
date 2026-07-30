// Market Data Types
export interface MarketQuote {
  symbol: string;
  name: string;
  price: number;
  change: number;
  changePercent: number;
  volume: number;
  marketCap?: number;
  high: number;
  low: number;
  open: number;
  previousClose: number;
  timestamp: string;
  dataStatus: DataStatus;
}

export type DataStatus = 'realtime' | 'delayed' | 'unavailable' | 'api_key_required';

export interface IndexQuote {
  symbol: string;
  name: string;
  price: number;
  change: number;
  changePercent: number;
  dataStatus: DataStatus;
}

// Chart Types
export interface ChartData {
  time: string;
  open: number;
  high: number;
  low: number;
  close: number;
  volume: number;
}

export type ChartInterval = '1D' | '1W' | '1M';
export type ChartPeriod = '1M' | '3M' | '6M' | '1Y' | '2Y' | '5Y' | '10Y';
export type ChartIndicator = 'MA5' | 'MA20' | 'MA60' | 'MA120' | 'BB' | 'RSI' | 'MACD';

// News Types
export interface NewsArticle {
  id: string;
  title: string;
  titleKr?: string;
  summary: string;
  summaryKr?: string;
  source: string;
  url: string;
  publishedAt: string;
  sentiment: 'positive' | 'negative' | 'neutral';
  relatedTickers: string[];
  importance: 'high' | 'medium' | 'low';
}

// Portfolio Types
export interface Portfolio {
  totalValue: number;
  totalCost: number;
  totalPnL: number;
  totalPnLPercent: number;
  dayPnL: number;
  dayPnLPercent: number;
  holdings: Holding[];
  cashBalance: number;
  lastUpdated: string;
  dataStatus: DataStatus;
}

export interface Holding {
  symbol: string;
  name: string;
  quantity: number;
  avgCost: number;
  currentPrice: number;
  totalValue: number;
  pnl: number;
  pnlPercent: number;
  weight: number;
  sector?: string;
  country?: string;
  currency?: string;
}

// Order Types
export interface Order {
  id: string;
  symbol: string;
  side: 'buy' | 'sell';
  type: 'market' | 'limit' | 'stop';
  quantity: number;
  price?: number;
  stopPrice?: number;
  status: 'pending' | 'filled' | 'cancelled' | 'rejected';
  filledAt?: string;
  createdAt: string;
  tradingMode: TradingMode;
}

export type TradingMode = 'paper' | 'live';

export interface OrderEntry {
  symbol: string;
  side: 'buy' | 'sell';
  type: 'market' | 'limit' | 'stop';
  quantity: number;
  price?: number;
  stopPrice?: number;
}

// Options Types
export interface OptionsChain {
  symbol: string;
  expirationDate: string;
  calls: OptionContract[];
  puts: OptionContract[];
  dataStatus: DataStatus;
}

export interface OptionContract {
  strike: number;
  bid: number;
  ask: number;
  last: number;
  volume: number;
  openInterest: number;
  impliedVolatility: number;
  delta: number;
  gamma: number;
  theta: number;
  vega: number;
  inTheMoney: boolean;
}

// User & Auth Types
export interface User {
  id: string;
  email: string;
  name: string;
  createdAt: string;
}

export interface AuthTokens {
  accessToken: string;
  refreshToken: string;
}

// Settings Types
export interface UserSettings {
  defaultSymbol: string;
  tradingMode: TradingMode;
  apiKeys: ApiKeySettings;
  notifications: NotificationSettings;
  aiModel: string;
  language: 'ko' | 'en';
  theme: 'dark';
}

export interface ApiKeySettings {
  alphaVantage?: string;
  finnhub?: string;
  openai?: string;
  broker?: string;
}

export interface NotificationSettings {
  priceAlerts: boolean;
  orderFills: boolean;
  newsAlerts: boolean;
  portfolioDigest: boolean;
}

// Layout Types
export interface LayoutConfig {
  id: string;
  name: string;
  panels: PanelConfig[];
}

export interface PanelConfig {
  i: string;
  x: number;
  y: number;
  w: number;
  h: number;
  minW?: number;
  minH?: number;
  maxW?: number;
  maxH?: number;
  widget: WidgetType;
  props?: Record<string, unknown>;
}

export type WidgetType =
  | 'quote'
  | 'chart'
  | 'news'
  | 'portfolio'
  | 'order'
  | 'watchlist'
  | 'options'
  | 'ai'
  | 'sec_filings'
  | 'macro';

// Watchlist Types
export interface WatchlistItem {
  symbol: string;
  name: string;
  price: number;
  change: number;
  changePercent: number;
  sparkline: number[];
  dataStatus: DataStatus;
}

// SEC Filings Types
export interface SECFiling {
  id: string;
  symbol: string;
  type: '10-K' | '10-Q' | '8-K' | '13-F' | 'S-1' | 'DEF 14A';
  title: string;
  summaryKr?: string;
  filedDate: string;
  url: string;
}

// Macro Data Types
export interface MacroData {
  interestRates: {
    fed: number;
    bok: number;
    ecb: number;
  };
  forex: ForexRate[];
  commodities: CommodityPrice[];
  dataStatus: DataStatus;
}

export interface ForexRate {
  pair: string;
  rate: number;
  change: number;
  changePercent: number;
}

export interface CommodityPrice {
  name: string;
  nameKr: string;
  price: number;
  change: number;
  changePercent: number;
  unit: string;
}

// AI Types
export interface AIMessage {
  id: string;
  role: 'user' | 'assistant' | 'system';
  content: string;
  timestamp: string;
}

export interface AIAnalysis {
  summary: string;
  sentiment: 'bullish' | 'bearish' | 'neutral';
  keyPoints: string[];
  recommendation?: string;
}
