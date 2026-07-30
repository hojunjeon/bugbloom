"""
관심 종목 관련 스키마
"""
from datetime import datetime
from typing import Optional, List

from pydantic import BaseModel, Field


class WatchlistItemCreate(BaseModel):
    """관심 종목 항목 추가 요청"""
    symbol: str = Field(..., description="종목 코드")
    note: Optional[str] = Field(None, description="메모")


class WatchlistItemResponse(BaseModel):
    """관심 종목 항목 응답"""
    id: int
    watchlist_id: int
    symbol: str
    added_at: datetime
    note: Optional[str] = None

    class Config:
        from_attributes = True


class WatchlistCreate(BaseModel):
    """관심 종목 리스트 생성 요청"""
    name: str = Field(..., description="리스트 이름")
    description: Optional[str] = Field(None, description="설명")


class WatchlistUpdate(BaseModel):
    """관심 종목 리스트 수정 요청"""
    name: Optional[str] = None
    description: Optional[str] = None


class WatchlistResponse(BaseModel):
    """관심 종목 리스트 응답"""
    id: int
    user_id: int
    name: str
    description: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    items: List[WatchlistItemResponse] = []

    class Config:
        from_attributes = True


class WatchlistListResponse(BaseModel):
    """관심 종목 리스트 목록 응답"""
    watchlists: List[WatchlistResponse]
    total: int
