"""
포트폴리오 관련 스키마
"""
from datetime import datetime
from typing import Optional, List

from pydantic import BaseModel, Field


class HoldingCreate(BaseModel):
    """보유 종목 생성 요청"""
    symbol: str = Field(..., description="종목 코드")
    quantity: float = Field(..., description="수량")
    avg_cost: float = Field(..., description="평균 매입가")
    currency: str = Field("USD", description="통화")


class HoldingResponse(BaseModel):
    """보유 종목 응답"""
    id: int
    portfolio_id: int
    symbol: str
    quantity: float
    avg_cost: float
    currency: str
    updated_at: datetime

    class Config:
        from_attributes = True


class TransactionCreate(BaseModel):
    """거래 생성 요청"""
    transaction_type: str = Field(..., description="거래 유형 (buy/sell)")
    symbol: str = Field(..., description="종목 코드")
    quantity: float = Field(..., gt=0, description="수량")
    price: float = Field(..., gt=0, description="가격")
    currency: str = Field("USD", description="통화")
    fee: float = Field(0.0, description="수수료")
    note: Optional[str] = Field(None, description="메모")


class TransactionResponse(BaseModel):
    """거래 내역 응답"""
    id: int
    portfolio_id: int
    transaction_type: str
    symbol: str
    quantity: float
    price: float
    currency: str
    fee: float
    note: Optional[str] = None
    executed_at: datetime
    created_at: datetime

    class Config:
        from_attributes = True


class PortfolioCreate(BaseModel):
    """포트폴리오 생성 요청"""
    name: str = Field(..., description="포트폴리오 이름")
    description: Optional[str] = Field(None, description="설명")
    broker_type: str = Field("manual", description="브로커 유형")
    is_paper: bool = Field(True, description="모의 투자 여부 (기본: True)")


class PortfolioUpdate(BaseModel):
    """포트폴리오 수정 요청"""
    name: Optional[str] = None
    description: Optional[str] = None


class PortfolioResponse(BaseModel):
    """포트폴리오 응답"""
    id: int
    user_id: int
    name: str
    description: Optional[str] = None
    broker_type: str
    is_paper: bool
    created_at: datetime
    updated_at: datetime
    holdings: List[HoldingResponse] = []
    transactions: List[TransactionResponse] = []

    class Config:
        from_attributes = True


class PortfolioListResponse(BaseModel):
    """포트폴리오 목록 응답"""
    portfolios: List[PortfolioResponse]
    total: int
