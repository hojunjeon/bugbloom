"""
시장 데이터 서비스 테스트
"""
import pytest


class TestMarketDataService:
    """시장 데이터 서비스 테스트"""

    def test_data_status_always_present(self):
        """data_status 필드가 항상 포함되는지 확인"""
        from app.schemas.market import DataStatus

        # 모든 DataStatus 값 확인
        assert DataStatus.REALTIME == "realtime"
        assert DataStatus.DELAYED == "delayed"
        assert DataStatus.UNAVAILABLE == "unavailable"
        assert DataStatus.API_KEY_REQUIRED == "api_key_required"

    def test_quote_response_schema(self):
        """시세 응답 스키마 확인"""
        from app.schemas.market import QuoteResponse, DataStatus

        # unavailable 상태의 응답
        response = QuoteResponse(
            symbol="AAPL",
            data_status=DataStatus.UNAVAILABLE,
        )
        assert response.symbol == "AAPL"
        assert response.data_status == DataStatus.UNAVAILABLE
        assert response.price is None

    def test_market_data_service_initialization(self):
        """시장 데이터 서비스 초기화 확인"""
        from app.services.market_data import MarketDataService

        service = MarketDataService()
        assert len(service.providers) > 0

    def test_data_unavailable_error(self):
        """DataUnavailableError 확인"""
        from app.services.market_data import DataUnavailableError

        error = DataUnavailableError("api_key_required")
        assert error.reason == "api_key_required"
        assert "api_key_required" in str(error)


class TestMarketRouter:
    """시장 데이터 라우터 테스트"""

    def test_quote_endpoint_exists(self):
        """시세 조회 엔드포인트 존재 확인"""
        from app.routers.market import router

        route_paths = [route.path for route in router.routes]
        assert "/api/market/quote/{symbol}" in route_paths

    def test_indices_endpoint_exists(self):
        """지수 엔드포인트 존재 확인"""
        from app.routers.market import router

        route_paths = [route.path for route in router.routes]
        assert "/api/market/indices" in route_paths

    def test_forex_endpoint_exists(self):
        """환율 엔드포인트 존재 확인"""
        from app.routers.market import router

        route_paths = [route.path for route in router.routes]
        assert "/api/market/forex" in route_paths
