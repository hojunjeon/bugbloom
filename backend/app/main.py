"""
BugBloom Terminal - FastAPI 메인 애플리케이션
"""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import init_db, close_db
from app.middleware.rate_limit import RateLimitMiddleware
from app.routers import auth, market, news, portfolio, watchlist, ai, options, orders, settings as settings_router, websocket


@asynccontextmanager
async def lifespan(app: FastAPI):
    """애플리케이션 생명주기 관리 (시작/종료)"""
    # 시작 시
    await init_db()
    yield
    # 종료 시
    await close_db()


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="BugBloom Terminal - 한국어 금융 터미널 백엔드 API",
    lifespan=lifespan,
)

# CORS 설정
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 레이트 리미팅
app.add_middleware(RateLimitMiddleware, requests_per_minute=120)

# 라우터 등록
app.include_router(auth.router)
app.include_router(market.router)
app.include_router(news.router)
app.include_router(portfolio.router)
app.include_router(watchlist.router)
app.include_router(ai.router)
app.include_router(options.router)
app.include_router(orders.router)
app.include_router(settings_router.router)
app.include_router(websocket.router)


@app.get("/")
async def root():
    """루트 엔드포인트"""
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "description": "BugBloom Terminal API - 한국어 금융 데이터 터미널",
        "docs": "/docs",
    }


@app.get("/health")
async def health_check():
    """헬스 체크 엔드포인트"""
    return {"status": "healthy", "version": settings.APP_VERSION}
