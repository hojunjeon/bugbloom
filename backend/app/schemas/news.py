"""
뉴스 관련 스키마
"""
from datetime import datetime
from typing import Optional, List

from pydantic import BaseModel, Field


class NewsArticle(BaseModel):
    """뉴스 기사"""
    id: str
    title: str
    summary: Optional[str] = None
    source: str
    url: str
    published_at: datetime
    sentiment: Optional[str] = None  # positive, negative, neutral
    sentiment_score: Optional[float] = None
    related_tickers: List[str] = []
    importance: Optional[str] = "normal"  # high, normal, low
    translated_title: Optional[str] = None  # 한국어 번역
    translated_summary: Optional[str] = None


class NewsListResponse(BaseModel):
    """뉴스 목록 응답"""
    articles: List[NewsArticle]
    total: int
    page: int
    per_page: int


class NewsTranslateResponse(BaseModel):
    """뉴스 번역 응답"""
    original_title: str
    translated_title: str
    original_summary: Optional[str] = None
    translated_summary: Optional[str] = None
