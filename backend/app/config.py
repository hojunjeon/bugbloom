"""
애플리케이션 설정 - 환경 변수에서 로드
"""
from typing import Optional


class Settings:
    """Pydantic-settings 스타일의 설정 클래스 (환경 변수에서 로드)"""

    # 애플리케이션 설정
    APP_NAME: str = "BugBloom Terminal"
    APP_VERSION: str = "0.1.0"
    DEBUG: bool = False

    # 데이터베이스
    DATABASE_URL: str = "sqlite+aiosqlite:///./bugbloom.db"

    # JWT 인증
    JWT_SECRET_KEY: str = "change-this-in-production"
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    JWT_REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"

    # 시장 데이터 API 키
    ALPHA_VANTAGE_KEY: Optional[str] = None
    YAHOO_FINANCE_KEY: Optional[str] = None
    FINNHUB_API_KEY: Optional[str] = None
    NEWS_API_KEY: Optional[str] = None

    # AI 어시스턴트
    GEMINI_API_KEY: Optional[str] = None

    # 브로커 API 키
    ALPACA_API_KEY: Optional[str] = None
    ALPACA_SECRET_KEY: Optional[str] = None
    ALPACA_BASE_URL: str = "https://paper-api.alpaca.markets"
    IB_ACCOUNT_ID: Optional[str] = None
    IB_GATEWAY_URL: str = "https://localhost:5000"
    KOREA_INVEST_APP_KEY: Optional[str] = None
    KOREA_INVEST_APP_SECRET: Optional[str] = None

    # SEC EDGAR
    SEC_USER_AGENT: str = "BugBloom Terminal admin@bugbloom.dev"

    # CORS 설정
    CORS_ORIGINS: list = ["http://localhost:3000", "http://localhost:8000"]

    def __init__(self):
        import os
        for field in self.__class__.__annotations__:
            env_value = os.environ.get(field)
            if env_value is not None:
                field_type = self.__class__.__annotations__.get(field)
                if field_type == bool:
                    setattr(self, field, env_value.lower() in ("true", "1", "yes"))
                elif field_type == int:
                    setattr(self, field, int(env_value))
                elif field_type == list:
                    setattr(self, field, [s.strip() for s in env_value.split(",")])
                else:
                    setattr(self, field, env_value)


settings = Settings()
