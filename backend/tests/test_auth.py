"""
인증 관련 테스트
"""
import pytest


class TestAuthService:
    """인증 서비스 테스트"""

    def test_password_hashing(self):
        """비밀번호 해싱 테스트"""
        from app.services.auth import hash_password, verify_password

        password = "test_password_123"
        hashed = hash_password(password)

        assert hashed != password
        assert verify_password(password, hashed) is True
        assert verify_password("wrong_password", hashed) is False

    def test_create_access_token(self):
        """액세스 토큰 생성 테스트"""
        from app.services.auth import create_access_token, decode_token

        data = {"sub": "1"}
        token = create_access_token(data)

        assert token is not None
        assert isinstance(token, str)

        # 토큰 디코딩 확인
        payload = decode_token(token)
        assert payload is not None
        assert payload["sub"] == "1"
        assert payload["type"] == "access"

    def test_create_refresh_token(self):
        """리프레시 토큰 생성 테스트"""
        from app.services.auth import create_refresh_token, decode_token

        data = {"sub": "1"}
        token = create_refresh_token(data)

        assert token is not None
        payload = decode_token(token)
        assert payload is not None
        assert payload["sub"] == "1"
        assert payload["type"] == "refresh"

    def test_decode_invalid_token(self):
        """유효하지 않은 토큰 디코딩 테스트"""
        from app.services.auth import decode_token

        result = decode_token("invalid_token_string")
        assert result is None


class TestAuthRouter:
    """인증 라우터 테스트"""

    def test_register_endpoint_exists(self):
        """회원가입 엔드포인트 존재 확인"""
        from app.routers.auth import router

        routes = [route.path for route in router.routes]
        assert "/api/auth/register" in routes

    def test_login_endpoint_exists(self):
        """로그인 엔드포인트 존재 확인"""
        from app.routers.auth import router

        routes = [route.path for route in router.routes]
        assert "/api/auth/login" in routes

    def test_refresh_endpoint_exists(self):
        """토큰 갱신 엔드포인트 존재 확인"""
        from app.routers.auth import router

        routes = [route.path for route in router.routes]
        assert "/api/auth/refresh" in routes
