"""
옵션 관련 스키마
"""
from datetime import datetime
from typing import Optional, List

from pydantic import BaseModel, Field

from app.schemas.market import DataStatus


class OptionContract(BaseModel):
    """옵션 계약 정보"""
    symbol: str
    strike: float
    expiration: str
    option_type: str  # call / put
    bid: Optional[float] = None
    ask: Optional[float] = None
    last: Optional[float] = None
    volume: Optional[int] = None
    open_interest: Optional[int] = None
    implied_volatility: Optional[float] = None
    delta: Optional[float] = None
    gamma: Optional[float] = None
    theta: Optional[float] = None
    vega: Optional[float] = None


class OptionsChainResponse(BaseModel):
    """옵션 체인 응답"""
    symbol: str
    expirations: List[str]
    calls: List[OptionContract]
    puts: List[OptionContract]
    data_status: DataStatus = DataStatus.UNAVAILABLE
