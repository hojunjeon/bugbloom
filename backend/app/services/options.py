"""
옵션 체인 데이터 서비스
"""
from typing import Optional, List, Dict, Any

import httpx

from app.config import settings


class OptionsService:
    """옵션 체인 데이터 서비스"""

    def __init__(self):
        self.yahoo_base_url = "https://query1.finance.yahoo.com/v7/finance/options"

    async def get_options_chain(
        self,
        symbol: str,
        expiration: Optional[str] = None,
    ) -> Dict[str, Any]:
        """옵션 체인 데이터 조회"""
        try:
            async with httpx.AsyncClient() as client:
                params = {}
                if expiration:
                    params["date"] = expiration

                response = await client.get(
                    f"{self.yahoo_base_url}/{symbol}",
                    params=params,
                    headers={"User-Agent": "BugBloom Terminal/0.1"},
                    timeout=10.0,
                )
                response.raise_for_status()
                data = response.json()

                option_chain = data.get("optionChain", {}).get("result", [{}])[0]
                expirations = option_chain.get("expirationDates", [])
                options = option_chain.get("options", [{}])[0] if option_chain.get("options") else {}

                calls = self._parse_contracts(options.get("calls", []))
                puts = self._parse_contracts(options.get("puts", []))

                # 만기일을 문자열로 변환
                from datetime import datetime
                exp_dates = []
                for ts in expirations:
                    try:
                        exp_dates.append(datetime.fromtimestamp(ts).strftime("%Y-%m-%d"))
                    except (ValueError, OSError):
                        pass

                return {
                    "symbol": symbol,
                    "expirations": exp_dates,
                    "calls": calls,
                    "puts": puts,
                    "data_status": "delayed" if calls or puts else "unavailable",
                }
        except Exception:
            return {
                "symbol": symbol,
                "expirations": [],
                "calls": [],
                "puts": [],
                "data_status": "unavailable",
            }

    def _parse_contracts(self, contracts: List[Dict]) -> List[Dict[str, Any]]:
        """옵션 계약 데이터 파싱"""
        parsed = []
        for contract in contracts:
            parsed.append({
                "symbol": contract.get("contractSymbol", ""),
                "strike": contract.get("strike", 0),
                "expiration": contract.get("expiration", ""),
                "option_type": "call" if "C" in contract.get("contractSymbol", "") else "put",
                "bid": contract.get("bid"),
                "ask": contract.get("ask"),
                "last": contract.get("lastPrice"),
                "volume": contract.get("volume"),
                "open_interest": contract.get("openInterest"),
                "implied_volatility": contract.get("impliedVolatility"),
                "delta": None,  # Greeks는 별도 계산 필요
                "gamma": None,
                "theta": None,
                "vega": None,
            })
        return parsed


# 글로벌 서비스 인스턴스
options_service = OptionsService()
