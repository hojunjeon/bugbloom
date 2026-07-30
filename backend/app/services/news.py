"""
뉴스 서비스 - 무료 API에서 뉴스를 가져와서 감성 분석 및 관련 티커 제공
Gemini API 키가 있으면 한국어 번역 지원
"""
from datetime import datetime
from typing import Optional, List, Dict, Any
import hashlib

import httpx

from app.config import settings


class NewsService:
    """뉴스 집계 서비스"""

    def __init__(self):
        self.finnhub_key = settings.FINNHUB_API_KEY
        self.news_api_key = settings.NEWS_API_KEY
        self.gemini_key = settings.GEMINI_API_KEY

    async def get_news(
        self,
        category: Optional[str] = None,
        ticker: Optional[str] = None,
        page: int = 1,
        per_page: int = 20,
    ) -> Dict[str, Any]:
        """뉴스 기사 조회"""
        articles = []

        # Finnhub에서 뉴스 가져오기
        if self.finnhub_key:
            finnhub_articles = await self._fetch_finnhub_news(ticker, category)
            articles.extend(finnhub_articles)

        # NewsAPI에서 뉴스 가져오기
        if self.news_api_key and not articles:
            newsapi_articles = await self._fetch_newsapi_news(ticker, category)
            articles.extend(newsapi_articles)

        # API 키가 없는 경우
        if not articles and not self.finnhub_key and not self.news_api_key:
            return {
                "articles": [],
                "total": 0,
                "page": page,
                "per_page": per_page,
                "message": "뉴스 API 키가 설정되지 않았습니다. FINNHUB_API_KEY 또는 NEWS_API_KEY를 설정해 주세요.",
            }

        # 페이지네이션 적용
        start = (page - 1) * per_page
        end = start + per_page
        paginated = articles[start:end]

        return {
            "articles": paginated,
            "total": len(articles),
            "page": page,
            "per_page": per_page,
        }

    async def _fetch_finnhub_news(
        self,
        ticker: Optional[str] = None,
        category: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """Finnhub에서 뉴스 가져오기"""
        try:
            async with httpx.AsyncClient() as client:
                params = {"token": self.finnhub_key}
                if ticker:
                    url = "https://finnhub.io/api/v1/company-news"
                    params["symbol"] = ticker
                    params["from"] = "2024-01-01"
                    params["to"] = "2025-12-31"
                else:
                    url = "https://finnhub.io/api/v1/news"
                    params["category"] = category or "general"

                response = await client.get(url, params=params, timeout=10.0)
                response.raise_for_status()
                data = response.json()

                articles = []
                for item in data[:50]:  # 최대 50개
                    article_id = hashlib.md5(
                        (item.get("headline", "") + str(item.get("datetime", ""))).encode()
                    ).hexdigest()[:12]

                    articles.append({
                        "id": article_id,
                        "title": item.get("headline", ""),
                        "summary": item.get("summary", ""),
                        "source": item.get("source", ""),
                        "url": item.get("url", ""),
                        "published_at": datetime.fromtimestamp(
                            item.get("datetime", 0)
                        ).isoformat(),
                        "sentiment": self._simple_sentiment(item.get("headline", "")),
                        "sentiment_score": None,
                        "related_tickers": item.get("related", "").split(",") if item.get("related") else [],
                        "importance": "normal",
                        "translated_title": None,
                        "translated_summary": None,
                    })
                return articles
        except (httpx.HTTPError, Exception):
            return []

    async def _fetch_newsapi_news(
        self,
        ticker: Optional[str] = None,
        category: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """NewsAPI에서 뉴스 가져오기"""
        try:
            async with httpx.AsyncClient() as client:
                params = {
                    "apiKey": self.news_api_key,
                    "language": "en",
                    "pageSize": 50,
                }
                if ticker:
                    params["q"] = ticker
                    url = "https://newsapi.org/v2/everything"
                else:
                    params["category"] = category or "business"
                    params["country"] = "us"
                    url = "https://newsapi.org/v2/top-headlines"

                response = await client.get(url, params=params, timeout=10.0)
                response.raise_for_status()
                data = response.json()

                articles = []
                for item in data.get("articles", []):
                    article_id = hashlib.md5(
                        (item.get("title", "") + str(item.get("publishedAt", ""))).encode()
                    ).hexdigest()[:12]

                    articles.append({
                        "id": article_id,
                        "title": item.get("title", ""),
                        "summary": item.get("description", ""),
                        "source": item.get("source", {}).get("name", ""),
                        "url": item.get("url", ""),
                        "published_at": item.get("publishedAt", ""),
                        "sentiment": self._simple_sentiment(item.get("title", "")),
                        "sentiment_score": None,
                        "related_tickers": [],
                        "importance": "normal",
                        "translated_title": None,
                        "translated_summary": None,
                    })
                return articles
        except (httpx.HTTPError, Exception):
            return []

    def _simple_sentiment(self, text: str) -> str:
        """간단한 규칙 기반 감성 분석"""
        text_lower = text.lower()
        positive_words = ["surge", "gain", "rise", "jump", "rally", "up", "growth", "record", "high"]
        negative_words = ["fall", "drop", "crash", "loss", "decline", "down", "low", "plunge", "fear"]

        pos_count = sum(1 for word in positive_words if word in text_lower)
        neg_count = sum(1 for word in negative_words if word in text_lower)

        if pos_count > neg_count:
            return "positive"
        elif neg_count > pos_count:
            return "negative"
        return "neutral"

    async def translate_article(self, article_id: str, title: str, summary: Optional[str] = None) -> Dict[str, Any]:
        """기사 한국어 번역 (Gemini API 또는 규칙 기반 플레이스홀더)"""
        if self.gemini_key:
            # Gemini API를 사용한 번역
            translated_title = await self._translate_with_gemini(title)
            translated_summary = await self._translate_with_gemini(summary) if summary else None
        else:
            # API 키 없으면 플레이스홀더
            translated_title = f"[번역 불가] {title}"
            translated_summary = f"[번역 불가] {summary}" if summary else None

        return {
            "original_title": title,
            "translated_title": translated_title,
            "original_summary": summary,
            "translated_summary": translated_summary,
        }

    async def _translate_with_gemini(self, text: str) -> str:
        """Gemini API를 사용한 번역"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"https://generativelanguage.googleapis.com/v1/models/gemini-pro:generateContent?key={self.gemini_key}",
                    json={
                        "contents": [{
                            "parts": [{"text": f"다음 영어 텍스트를 한국어로 번역해 주세요. 번역만 출력하세요:\n\n{text}"}]
                        }]
                    },
                    timeout=15.0,
                )
                response.raise_for_status()
                data = response.json()
                candidates = data.get("candidates", [])
                if candidates:
                    content = candidates[0].get("content", {})
                    parts = content.get("parts", [])
                    if parts:
                        return parts[0].get("text", f"[번역 실패] {text}")
        except Exception:
            pass
        return f"[번역 실패] {text}"


# 글로벌 서비스 인스턴스
news_service = NewsService()
