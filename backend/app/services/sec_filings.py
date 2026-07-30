"""
SEC EDGAR API 통합 서비스
10-K, 10-Q, 8-K 공시 문서 조회
"""
from typing import Optional, List, Dict, Any

import httpx

from app.config import settings


class SECFilingsService:
    """SEC EDGAR API 서비스"""

    def __init__(self):
        self.base_url = "https://efts.sec.gov/LATEST/search-index"
        self.edgar_url = "https://data.sec.gov"
        self.user_agent = settings.SEC_USER_AGENT

    async def get_filings(
        self,
        ticker: str,
        filing_type: Optional[str] = None,
        limit: int = 10,
    ) -> Dict[str, Any]:
        """공시 문서 목록 조회"""
        try:
            cik = await self._get_cik(ticker)
            if not cik:
                return {"filings": [], "total": 0, "message": "CIK를 찾을 수 없습니다."}

            filings = await self._fetch_filings(cik, filing_type, limit)
            return {
                "ticker": ticker,
                "cik": cik,
                "filings": filings,
                "total": len(filings),
            }
        except Exception as e:
            return {
                "ticker": ticker,
                "filings": [],
                "total": 0,
                "error": f"SEC 데이터 조회 실패: {str(e)}",
            }

    async def _get_cik(self, ticker: str) -> Optional[str]:
        """티커로 CIK 번호 조회"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.edgar_url}/submissions/CIK{ticker.upper()}.json",
                    headers={"User-Agent": self.user_agent},
                    timeout=10.0,
                )
                if response.status_code == 200:
                    data = response.json()
                    return data.get("cik", None)

                # 티커 맵핑 파일에서 조회
                response = await client.get(
                    "https://www.sec.gov/files/company_tickers.json",
                    headers={"User-Agent": self.user_agent},
                    timeout=10.0,
                )
                response.raise_for_status()
                tickers_data = response.json()
                for entry in tickers_data.values():
                    if entry.get("ticker", "").upper() == ticker.upper():
                        return str(entry.get("cik_str", "")).zfill(10)
        except Exception:
            pass
        return None

    async def _fetch_filings(
        self,
        cik: str,
        filing_type: Optional[str] = None,
        limit: int = 10,
    ) -> List[Dict[str, Any]]:
        """CIK로 공시 문서 조회"""
        try:
            cik_padded = cik.zfill(10)
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.edgar_url}/submissions/CIK{cik_padded}.json",
                    headers={"User-Agent": self.user_agent},
                    timeout=10.0,
                )
                response.raise_for_status()
                data = response.json()

                recent = data.get("filings", {}).get("recent", {})
                forms = recent.get("form", [])
                dates = recent.get("filingDate", [])
                accession_numbers = recent.get("accessionNumber", [])
                primary_docs = recent.get("primaryDocument", [])

                filings = []
                for i in range(min(len(forms), 100)):
                    form = forms[i]
                    # 필터링
                    if filing_type and form != filing_type:
                        continue

                    if form in ["10-K", "10-Q", "8-K", "10-K/A", "10-Q/A", "8-K/A"]:
                        acc_no = accession_numbers[i].replace("-", "")
                        filings.append({
                            "form_type": form,
                            "filing_date": dates[i] if i < len(dates) else None,
                            "accession_number": accession_numbers[i] if i < len(accession_numbers) else None,
                            "document_url": (
                                f"{self.edgar_url}/Archives/edgar/data/{cik_padded}/{acc_no}/"
                                f"{primary_docs[i]}"
                            ) if i < len(primary_docs) else None,
                        })

                    if len(filings) >= limit:
                        break

                return filings
        except Exception:
            return []

    async def get_filing_detail(self, accession_number: str, cik: str) -> Dict[str, Any]:
        """공시 문서 상세 정보 조회"""
        try:
            cik_padded = cik.zfill(10)
            acc_no = accession_number.replace("-", "")
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.edgar_url}/Archives/edgar/data/{cik_padded}/{acc_no}/index.json",
                    headers={"User-Agent": self.user_agent},
                    timeout=10.0,
                )
                response.raise_for_status()
                return response.json()
        except Exception as e:
            return {"error": f"문서 상세 조회 실패: {str(e)}"}


# 글로벌 서비스 인스턴스
sec_filings_service = SECFilingsService()
