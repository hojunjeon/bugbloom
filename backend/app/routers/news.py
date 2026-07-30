"""
뉴스 라우터 - 뉴스 조회 및 번역
"""
from typing import Optional

from fastapi import APIRouter, Query

from app.services.news import news_service
from app.schemas.news import NewsListResponse, NewsTranslateResponse

router = APIRouter(prefix="/api/news", tags=["뉴스"])


@router.get("", response_model=NewsListResponse)
async def get_news(
    category: Optional[str] = Query(None, description="카테고리: business, technology, general"),
    ticker: Optional[str] = Query(None, description="관련 종목 코드"),
    page: int = Query(1, ge=1, description="페이지 번호"),
    per_page: int = Query(20, ge=1, le=100, description="페이지당 항목 수"),
):
    """뉴스 기사 목록 조회"""
    result = await news_service.get_news(
        category=category,
        ticker=ticker,
        page=page,
        per_page=per_page,
    )
    return NewsListResponse(
        articles=result.get("articles", []),
        total=result.get("total", 0),
        page=result.get("page", page),
        per_page=result.get("per_page", per_page),
    )


@router.get("/{article_id}/translate", response_model=NewsTranslateResponse)
async def translate_article(
    article_id: str,
    title: str = Query(..., description="번역할 제목"),
    summary: Optional[str] = Query(None, description="번역할 요약"),
):
    """뉴스 기사 한국어 번역"""
    result = await news_service.translate_article(article_id, title, summary)
    return NewsTranslateResponse(
        original_title=result["original_title"],
        translated_title=result["translated_title"],
        original_summary=result.get("original_summary"),
        translated_summary=result.get("translated_summary"),
    )
