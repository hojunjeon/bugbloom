"""
시장 데이터 관련 스키마
"""
from datetime import datetime
from typing import Optional, List
from enum import Enum

from pydantic import BaseModel, Field


class DataStatus(str, Enum):
    """데이터 상태 - 항상 표시해야 함"""
    REALTIME = "realtime"
    DELAYED = "delayed"
    UNAVAILABLE = "unavailable"
    API_KEY_REQUIRED = "api_key_required"


class QuoteResponse(BaseModel):
    """주식 시세 응답"""
    symbol: str
    price: Optional[float] = None
    change: Optional[float] = None
    change_percent: Optional[float] = None
    volume: Optional[int] = None
    high: Optional[float] = None
    low: Optional[float] = None
    open: Optional[float] = None
    previous_close: Optional[float] = None
    market_cap: Optional[float] = None
    timestamp: Optional[datetime] = None
    data_status: DataStatus = DataStatus.UNAVAILABLE
    provider: Optional[str] = None


class BatchQuoteResponse(BaseModel):
    """배치 시세 응답"""
    quotes: List[QuoteResponse]
    data_status: DataStatus


class HistoryPoint(BaseModel):
    """과거 가격 데이터 포인트"""
    date: str
    open: float
    high: float
    low: float
    close: float
    volume: int


class HistoryResponse(BaseModel):
    """과거 가격 데이터 응답"""
    symbol: str
    period: str
    data: List[HistoryPoint]
    data_status: DataStatus


class IndexData(BaseModel):
    """주요 지수 데이터"""
    symbol: str
    name: str
    value: Optional[float] = None
    change: Optional[float] = None
    change_percent: Optional[float] = None
    data_status: DataStatus = DataStatus.UNAVAILABLE


class ForexRate(BaseModel):
    """환율 데이터"""
    pair: str
    rate: Optional[float] = None
    change: Optional[float] = None
    data_status: DataStatus = DataStatus.UNAVAILABLE


class CommodityData(BaseModel):
    """원자재 데이터"""
    name: str
    symbol: str
    price: Optional[float] = None
    change: Optional[float] = None
    unit: str = "USD"
    data_status: DataStatus = DataStatus.UNAVAILABLE


class InterestRateData(BaseModel):
    """금리 데이터"""
    name: str
    rate: Optional[float] = None
    change: Optional[float] = None
    data_status: DataStatus = DataStatus.UNAVAILABLE
