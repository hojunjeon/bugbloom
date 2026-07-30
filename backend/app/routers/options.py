"""
옵션 라우터 - 옵션 체인 데이터
"""
from typing import Optional

from fastapi import APIRouter, Query

from app.services.options import options_service
from app.schemas.options import OptionsChainResponse
from app.schemas.market import DataStatus

router = APIRouter(prefix="/api/options", tags=["옵션"])


@router.get("/chain/{symbol}", response_model=OptionsChainResponse)
async def get_options_chain(
    symbol: str,
    expiration: Optional[str] = Query(None, description="만기일 (YYYY-MM-DD)"),
):
    """옵션 체인 데이터 조회"""
    data = await options_service.get_options_chain(symbol.upper(), expiration)
    return OptionsChainResponse(
        symbol=data.get("symbol", symbol),
        expirations=data.get("expirations", []),
        calls=data.get("calls", []),
        puts=data.get("puts", []),
        data_status=DataStatus(data.get("data_status", "unavailable")),
    )
