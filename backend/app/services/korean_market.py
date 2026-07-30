"""
한국 시장 데이터 서비스 - KRX/DART 오픈 API 구조
한국 투자증권 API 연동
"""
from typing import Optional, List, Dict, Any

import httpx

from app.config import settings


class KoreanMarketService:
    """한국 시장 데이터 서비스"""

    def __init__(self):
        self.app_key = settings.KOREA_INVEST_APP_KEY
        self.app_secret = settings.KOREA_INVEST_APP_SECRET
        self.dart_base_url = "https://opendart.fss.or.kr/api"
        self.krx_base_url = "http://data.krx.co.kr/comm/bldAttendant/getJsonData.cmd"

    async def get_kospi_stocks(self, limit: int = 50) -> Dict[str, Any]:
        """코스피 종목 목록"""
        # KRX API를 통한 종목 데이터 (API 키 없이도 시도)
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    self.krx_base_url,
                    data={
                        "bld": "dbms/MDC/STAT/standard/MDCSTAT01501",
                        "mktId": "STK",
                        "share": "1",
                    },
                    headers={"User-Agent": "BugBloom Terminal/0.1"},
                    timeout=10.0,
                )
                response.raise_for_status()
                data = response.json()
                items = data.get("OutBlock_1", [])[:limit]
                return {
                    "stocks": items,
                    "total": len(items),
                    "data_status": "delayed",
                }
        except Exception:
            return {
                "stocks": [],
                "total": 0,
                "data_status": "unavailable",
                "message": "KRX 데이터를 가져올 수 없습니다.",
            }

    async def get_kosdaq_stocks(self, limit: int = 50) -> Dict[str, Any]:
        """코스닥 종목 목록"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    self.krx_base_url,
                    data={
                        "bld": "dbms/MDC/STAT/standard/MDCSTAT01501",
                        "mktId": "KSQ",
                        "share": "1",
                    },
                    headers={"User-Agent": "BugBloom Terminal/0.1"},
                    timeout=10.0,
                )
                response.raise_for_status()
                data = response.json()
                items = data.get("OutBlock_1", [])[:limit]
                return {
                    "stocks": items,
                    "total": len(items),
                    "data_status": "delayed",
                }
        except Exception:
            return {
                "stocks": [],
                "total": 0,
                "data_status": "unavailable",
                "message": "KRX 데이터를 가져올 수 없습니다.",
            }

    async def get_stock_quote(self, symbol: str) -> Dict[str, Any]:
        """한국 종목 시세 조회"""
        if not self.app_key or not self.app_secret:
            return {
                "symbol": symbol,
                "price": None,
                "data_status": "api_key_required",
                "message": "한국투자증권 API 키가 필요합니다. KOREA_INVEST_APP_KEY를 설정해 주세요.",
            }

        try:
            token = await self._get_access_token()
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    "https://openapi.koreainvestment.com:9443/uapi/domestic-stock/v1/quotations/inquire-price",
                    params={"FID_COND_MRKT_DIV_CODE": "J", "FID_INPUT_ISCD": symbol},
                    headers={
                        "authorization": f"Bearer {token}",
                        "appkey": self.app_key,
                        "appsecret": self.app_secret,
                        "tr_id": "FHKST01010100",
                    },
                    timeout=10.0,
                )
                response.raise_for_status()
                data = response.json()
                output = data.get("output", {})
                return {
                    "symbol": symbol,
                    "price": float(output.get("stck_prpr", 0)),
                    "change": float(output.get("prdy_vrss", 0)),
                    "change_percent": float(output.get("prdy_ctrt", 0)),
                    "volume": int(output.get("acml_vol", 0)),
                    "high": float(output.get("stck_hgpr", 0)),
                    "low": float(output.get("stck_lwpr", 0)),
                    "data_status": "delayed",
                }
        except Exception:
            return {
                "symbol": symbol,
                "price": None,
                "data_status": "unavailable",
                "message": "한국 시장 데이터를 가져올 수 없습니다.",
            }

    async def _get_access_token(self) -> str:
        """한국투자증권 API 액세스 토큰 발급"""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                "https://openapi.koreainvestment.com:9443/oauth2/tokenP",
                json={
                    "grant_type": "client_credentials",
                    "appkey": self.app_key,
                    "appsecret": self.app_secret,
                },
                timeout=10.0,
            )
            response.raise_for_status()
            data = response.json()
            return data.get("access_token", "")

    async def get_dart_disclosures(
        self,
        corp_code: Optional[str] = None,
        limit: int = 20,
    ) -> Dict[str, Any]:
        """DART 공시 정보 조회"""
        # DART API 키가 필요하지만 기본 구조 제공
        return {
            "disclosures": [],
            "total": 0,
            "data_status": "api_key_required",
            "message": "DART 공시 조회를 위해 DART API 키가 필요합니다.",
        }


# 글로벌 서비스 인스턴스
korean_market_service = KoreanMarketService()
