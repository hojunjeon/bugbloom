"""
시장 데이터 서비스 - 여러 데이터 제공자에서 집계
각 제공자는 데이터를 반환하거나 DataUnavailableError를 발생시킴
응답에는 항상 data_status 필드 포함: 'realtime', 'delayed', 'unavailable', 'api_key_required'
절대 가짜 데이터를 실제 데이터로 표시하지 않음
"""
from datetime import datetime
from typing import Optional, List, Dict, Any

import httpx

from app.config import settings


class DataUnavailableError(Exception):
    """데이터를 가져올 수 없을 때 발생하는 오류"""
    def __init__(self, reason: str = "unavailable"):
        self.reason = reason
        super().__init__(f"데이터를 사용할 수 없습니다: {reason}")


class MarketDataProvider:
    """기본 시장 데이터 제공자"""

    async def get_quote(self, symbol: str) -> Dict[str, Any]:
        raise DataUnavailableError("provider_not_implemented")

    async def get_history(self, symbol: str, period: str = "1M") -> Dict[str, Any]:
        raise DataUnavailableError("provider_not_implemented")


class AlphaVantageProvider(MarketDataProvider):
    """Alpha Vantage 데이터 제공자"""

    def __init__(self):
        self.api_key = settings.ALPHA_VANTAGE_KEY
        self.base_url = "https://www.alphavantage.co/query"

    async def get_quote(self, symbol: str) -> Dict[str, Any]:
        if not self.api_key:
            raise DataUnavailableError("api_key_required")

        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    self.base_url,
                    params={
                        "function": "GLOBAL_QUOTE",
                        "symbol": symbol,
                        "apikey": self.api_key,
                    },
                    timeout=10.0,
                )
                response.raise_for_status()
                data = response.json()

                global_quote = data.get("Global Quote", {})
                if not global_quote:
                    raise DataUnavailableError("unavailable")

                return {
                    "symbol": symbol,
                    "price": float(global_quote.get("05. price", 0)),
                    "change": float(global_quote.get("09. change", 0)),
                    "change_percent": float(
                        global_quote.get("10. change percent", "0%").replace("%", "")
                    ),
                    "volume": int(global_quote.get("06. volume", 0)),
                    "high": float(global_quote.get("03. high", 0)),
                    "low": float(global_quote.get("04. low", 0)),
                    "open": float(global_quote.get("02. open", 0)),
                    "previous_close": float(global_quote.get("08. previous close", 0)),
                    "data_status": "delayed",  # Alpha Vantage 데이터는 지연됨
                    "provider": "alpha_vantage",
                }
        except httpx.HTTPError:
            raise DataUnavailableError("unavailable")

    async def get_history(self, symbol: str, period: str = "1M") -> Dict[str, Any]:
        if not self.api_key:
            raise DataUnavailableError("api_key_required")

        try:
            function = "TIME_SERIES_DAILY"
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    self.base_url,
                    params={
                        "function": function,
                        "symbol": symbol,
                        "apikey": self.api_key,
                        "outputsize": "compact",
                    },
                    timeout=10.0,
                )
                response.raise_for_status()
                data = response.json()

                time_series = data.get("Time Series (Daily)", {})
                if not time_series:
                    raise DataUnavailableError("unavailable")

                points = []
                for date_str, values in sorted(time_series.items()):
                    points.append({
                        "date": date_str,
                        "open": float(values["1. open"]),
                        "high": float(values["2. high"]),
                        "low": float(values["3. low"]),
                        "close": float(values["4. close"]),
                        "volume": int(values["5. volume"]),
                    })

                return {
                    "symbol": symbol,
                    "period": period,
                    "data": points,
                    "data_status": "delayed",
                    "provider": "alpha_vantage",
                }
        except httpx.HTTPError:
            raise DataUnavailableError("unavailable")


class YahooFinanceProvider(MarketDataProvider):
    """Yahoo Finance 스타일 HTTP 제공자"""

    def __init__(self):
        self.base_url = "https://query1.finance.yahoo.com/v8/finance"

    async def get_quote(self, symbol: str) -> Dict[str, Any]:
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.base_url}/chart/{symbol}",
                    params={"interval": "1d", "range": "1d"},
                    headers={"User-Agent": "BugBloom Terminal/0.1"},
                    timeout=10.0,
                )
                response.raise_for_status()
                data = response.json()

                chart = data.get("chart", {}).get("result", [{}])[0]
                meta = chart.get("meta", {})
                if not meta:
                    raise DataUnavailableError("unavailable")

                price = meta.get("regularMarketPrice", 0)
                prev_close = meta.get("chartPreviousClose", 0)
                change = price - prev_close if price and prev_close else 0
                change_pct = (change / prev_close * 100) if prev_close else 0

                return {
                    "symbol": symbol,
                    "price": price,
                    "change": change,
                    "change_percent": change_pct,
                    "volume": meta.get("regularMarketVolume"),
                    "high": meta.get("regularMarketDayHigh"),
                    "low": meta.get("regularMarketDayLow"),
                    "open": meta.get("regularMarketOpen"),
                    "previous_close": prev_close,
                    "data_status": "delayed",
                    "provider": "yahoo_finance",
                }
        except (httpx.HTTPError, KeyError, IndexError):
            raise DataUnavailableError("unavailable")


class MarketDataService:
    """
    시장 데이터 집계 서비스
    여러 제공자에서 데이터를 가져오고, 실패 시 다음 제공자로 폴백
    응답에는 항상 data_status 필드 포함
    """

    def __init__(self):
        self.providers: List[MarketDataProvider] = [
            YahooFinanceProvider(),
            AlphaVantageProvider(),
        ]

    async def get_quote(self, symbol: str) -> Dict[str, Any]:
        """종목 시세 조회 - 제공자 순서대로 시도"""
        last_error = None
        for provider in self.providers:
            try:
                return await provider.get_quote(symbol)
            except DataUnavailableError as e:
                last_error = e
                continue

        # 모든 제공자가 실패한 경우
        return {
            "symbol": symbol,
            "price": None,
            "change": None,
            "change_percent": None,
            "volume": None,
            "data_status": last_error.reason if last_error else "unavailable",
            "provider": None,
        }

    async def get_batch_quotes(self, symbols: List[str]) -> Dict[str, Any]:
        """여러 종목 시세 일괄 조회"""
        quotes = []
        for symbol in symbols:
            quote = await self.get_quote(symbol)
            quotes.append(quote)

        # 전체 상태는 개별 상태 중 최상의 상태
        statuses = [q.get("data_status", "unavailable") for q in quotes]
        if "realtime" in statuses:
            overall_status = "realtime"
        elif "delayed" in statuses:
            overall_status = "delayed"
        elif "api_key_required" in statuses:
            overall_status = "api_key_required"
        else:
            overall_status = "unavailable"

        return {"quotes": quotes, "data_status": overall_status}

    async def get_history(self, symbol: str, period: str = "1M") -> Dict[str, Any]:
        """과거 가격 데이터 조회"""
        last_error = None
        for provider in self.providers:
            try:
                return await provider.get_history(symbol, period)
            except DataUnavailableError as e:
                last_error = e
                continue

        return {
            "symbol": symbol,
            "period": period,
            "data": [],
            "data_status": last_error.reason if last_error else "unavailable",
        }

    async def get_indices(self) -> List[Dict[str, Any]]:
        """주요 지수 데이터"""
        indices_symbols = ["^GSPC", "^DJI", "^IXIC", "^KS11", "^KQ11"]
        indices_names = {
            "^GSPC": "S&P 500",
            "^DJI": "다우존스",
            "^IXIC": "나스닥",
            "^KS11": "코스피",
            "^KQ11": "코스닥",
        }
        results = []
        for symbol in indices_symbols:
            quote = await self.get_quote(symbol)
            results.append({
                "symbol": symbol,
                "name": indices_names.get(symbol, symbol),
                "value": quote.get("price"),
                "change": quote.get("change"),
                "change_percent": quote.get("change_percent"),
                "data_status": quote.get("data_status", "unavailable"),
            })
        return results

    async def get_forex(self) -> List[Dict[str, Any]]:
        """주요 환율 데이터"""
        pairs = ["USDKRW=X", "EURUSD=X", "USDJPY=X", "GBPUSD=X"]
        pair_names = {
            "USDKRW=X": "USD/KRW",
            "EURUSD=X": "EUR/USD",
            "USDJPY=X": "USD/JPY",
            "GBPUSD=X": "GBP/USD",
        }
        results = []
        for symbol in pairs:
            quote = await self.get_quote(symbol)
            results.append({
                "pair": pair_names.get(symbol, symbol),
                "rate": quote.get("price"),
                "change": quote.get("change"),
                "data_status": quote.get("data_status", "unavailable"),
            })
        return results

    async def get_commodities(self) -> List[Dict[str, Any]]:
        """원자재 데이터"""
        commodities = {
            "GC=F": ("금", "USD/oz"),
            "SI=F": ("은", "USD/oz"),
            "CL=F": ("원유 (WTI)", "USD/barrel"),
        }
        results = []
        for symbol, (name, unit) in commodities.items():
            quote = await self.get_quote(symbol)
            results.append({
                "name": name,
                "symbol": symbol,
                "price": quote.get("price"),
                "change": quote.get("change"),
                "unit": unit,
                "data_status": quote.get("data_status", "unavailable"),
            })
        return results

    async def get_rates(self) -> List[Dict[str, Any]]:
        """금리 데이터"""
        # 금리 데이터는 별도 API가 필요하므로 기본적으로 unavailable 반환
        return [
            {"name": "미국 10년물 국채", "rate": None, "change": None, "data_status": "unavailable"},
            {"name": "미국 2년물 국채", "rate": None, "change": None, "data_status": "unavailable"},
            {"name": "한국 3년물 국채", "rate": None, "change": None, "data_status": "unavailable"},
        ]

    async def search_symbols(self, query: str) -> List[Dict[str, Any]]:
        """종목 검색 - 주요 심볼 목록에서 검색"""
        # 기본 심볼 사전 (외부 API 없이 기본 검색 지원)
        known_symbols = [
            {"symbol": "AAPL", "name": "Apple Inc.", "type": "stock", "exchange": "NASDAQ"},
            {"symbol": "GOOGL", "name": "Alphabet Inc.", "type": "stock", "exchange": "NASDAQ"},
            {"symbol": "MSFT", "name": "Microsoft Corp.", "type": "stock", "exchange": "NASDAQ"},
            {"symbol": "AMZN", "name": "Amazon.com Inc.", "type": "stock", "exchange": "NASDAQ"},
            {"symbol": "TSLA", "name": "Tesla Inc.", "type": "stock", "exchange": "NASDAQ"},
            {"symbol": "META", "name": "Meta Platforms Inc.", "type": "stock", "exchange": "NASDAQ"},
            {"symbol": "NVDA", "name": "NVIDIA Corp.", "type": "stock", "exchange": "NASDAQ"},
            {"symbol": "005930.KS", "name": "삼성전자", "type": "stock", "exchange": "KRX"},
            {"symbol": "000660.KS", "name": "SK하이닉스", "type": "stock", "exchange": "KRX"},
            {"symbol": "035420.KS", "name": "NAVER", "type": "stock", "exchange": "KRX"},
            {"symbol": "035720.KS", "name": "카카오", "type": "stock", "exchange": "KRX"},
        ]
        q = query.upper()
        results = [
            s for s in known_symbols
            if q in s["symbol"].upper() or q in s["name"].upper()
        ]
        return results


# 글로벌 서비스 인스턴스
market_data_service = MarketDataService()
