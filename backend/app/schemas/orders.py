"""
주문 관련 스키마
"""
from datetime import datetime
from typing import Optional, List
from enum import Enum

from pydantic import BaseModel, Field


class OrderSide(str, Enum):
    BUY = "buy"
    SELL = "sell"


class OrderType(str, Enum):
    MARKET = "market"
    LIMIT = "limit"
    STOP = "stop"
    STOP_LIMIT = "stop_limit"


class OrderStatus(str, Enum):
    PENDING = "pending"
    FILLED = "filled"
    PARTIALLY_FILLED = "partially_filled"
    CANCELLED = "cancelled"
    REJECTED = "rejected"


class OrderCreateRequest(BaseModel):
    """주문 생성 요청"""
    symbol: str = Field(..., description="종목 코드")
    side: OrderSide = Field(..., description="매수/매도")
    order_type: OrderType = Field(OrderType.MARKET, description="주문 유형")
    quantity: float = Field(..., gt=0, description="수량")
    limit_price: Optional[float] = Field(None, description="지정가 (limit 주문 시)")
    stop_price: Optional[float] = Field(None, description="스톱가")
    portfolio_id: int = Field(..., description="포트폴리오 ID")
    is_paper: bool = Field(True, description="모의 투자 여부 (기본: True)")


class OrderResponse(BaseModel):
    """주문 응답"""
    id: str
    symbol: str
    side: str
    order_type: str
    quantity: float
    filled_quantity: float = 0.0
    limit_price: Optional[float] = None
    stop_price: Optional[float] = None
    status: str
    is_paper: bool = True
    created_at: datetime
    filled_at: Optional[datetime] = None


class OrderHistoryResponse(BaseModel):
    """주문 내역 응답"""
    orders: List[OrderResponse]
    total: int
