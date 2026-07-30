"""
간단한 레이트 리미팅 미들웨어
"""
import time
from collections import defaultdict
from typing import Dict, Tuple

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse


class RateLimitMiddleware(BaseHTTPMiddleware):
    """
    간단한 인메모리 레이트 리미터
    IP 주소 기반으로 요청 수를 제한
    """

    def __init__(self, app, requests_per_minute: int = 60):
        super().__init__(app)
        self.requests_per_minute = requests_per_minute
        self.request_counts: Dict[str, list] = defaultdict(list)

    async def dispatch(self, request: Request, call_next) -> Response:
        client_ip = request.client.host if request.client else "unknown"

        # WebSocket은 레이트 리미팅에서 제외
        if request.url.path.startswith("/ws"):
            return await call_next(request)

        # 현재 시간
        now = time.time()
        minute_ago = now - 60

        # 1분 이내의 요청만 유지
        self.request_counts[client_ip] = [
            t for t in self.request_counts[client_ip] if t > minute_ago
        ]

        # 제한 초과 확인
        if len(self.request_counts[client_ip]) >= self.requests_per_minute:
            return JSONResponse(
                status_code=429,
                content={
                    "detail": "요청 한도를 초과했습니다. 잠시 후 다시 시도해 주세요.",
                    "retry_after": 60,
                },
                headers={"Retry-After": "60"},
            )

        # 요청 기록
        self.request_counts[client_ip].append(now)

        # 요청 처리
        response = await call_next(request)

        # 레이트 리밋 헤더 추가
        remaining = self.requests_per_minute - len(self.request_counts[client_ip])
        response.headers["X-RateLimit-Limit"] = str(self.requests_per_minute)
        response.headers["X-RateLimit-Remaining"] = str(max(0, remaining))

        return response
