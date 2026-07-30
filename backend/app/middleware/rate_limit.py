"""
간단한 레이트 리미팅 미들웨어

NOTE: 이 구현은 인메모리 기반으로 다음 제한사항이 있습니다:
- 프로세스 재시작 시 카운터 초기화
- 다중 워커(worker) 환경에서 워커 수만큼 실질 제한이 배가됨
- IP 목록이 무한 증가할 수 있음 (주기적 정리 미구현)

프로덕션 환경에서는 Redis 기반 레이트 리미터를 사용해야 합니다:
- REDIS_URL 설정이 있으면 Redis를 사용하도록 확장 가능
- docker-compose에 Redis 서비스가 이미 프로비저닝되어 있음
"""
import time
from collections import defaultdict
from typing import Dict

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse


class RateLimitMiddleware(BaseHTTPMiddleware):
    """
    인메모리 레이트 리미터 (개발용)
    IP 주소 기반으로 요청 수를 제한

    프로덕션에서는 Redis 기반으로 교체 필요 (REDIS_URL 환경 변수 참조)
    """

    def __init__(self, app, requests_per_minute: int = 60):
        super().__init__(app)
        self.requests_per_minute = requests_per_minute
        self.request_counts: Dict[str, list] = defaultdict(list)
        self._last_cleanup = time.time()
        self._cleanup_interval = 300  # 5분마다 오래된 IP 정리

    def _cleanup_stale_entries(self, now: float):
        """오래된 IP 엔트리 정리 (메모리 누수 방지)"""
        if now - self._last_cleanup < self._cleanup_interval:
            return
        self._last_cleanup = now
        minute_ago = now - 60
        stale_keys = [
            ip for ip, timestamps in self.request_counts.items()
            if not timestamps or timestamps[-1] < minute_ago
        ]
        for key in stale_keys:
            del self.request_counts[key]

    async def dispatch(self, request: Request, call_next) -> Response:
        client_ip = request.client.host if request.client else "unknown"

        # WebSocket은 레이트 리미팅에서 제외
        if request.url.path.startswith("/ws"):
            return await call_next(request)

        # 현재 시간
        now = time.time()
        minute_ago = now - 60

        # 주기적으로 오래된 엔트리 정리
        self._cleanup_stale_entries(now)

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
