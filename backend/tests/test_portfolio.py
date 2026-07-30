"""
포트폴리오 관련 테스트
"""
import pytest


class TestPortfolioSchemas:
    """포트폴리오 스키마 테스트"""

    def test_portfolio_create_paper_default(self):
        """포트폴리오 생성 시 모의 투자가 기본값인지 확인"""
        from app.schemas.portfolio import PortfolioCreate

        portfolio = PortfolioCreate(name="테스트 포트폴리오")
        assert portfolio.is_paper is True
        assert portfolio.broker_type == "manual"

    def test_portfolio_create_with_broker(self):
        """브로커 연동 포트폴리오 생성"""
        from app.schemas.portfolio import PortfolioCreate

        portfolio = PortfolioCreate(
            name="Alpaca 포트폴리오",
            broker_type="alpaca",
            is_paper=False,  # 실전 거래 명시적 설정
        )
        assert portfolio.is_paper is False
        assert portfolio.broker_type == "alpaca"

    def test_transaction_create_validation(self):
        """거래 생성 유효성 검사"""
        from app.schemas.portfolio import TransactionCreate

        transaction = TransactionCreate(
            transaction_type="buy",
            symbol="AAPL",
            quantity=10,
            price=150.0,
        )
        assert transaction.symbol == "AAPL"
        assert transaction.quantity == 10
        assert transaction.currency == "USD"


class TestPortfolioRouter:
    """포트폴리오 라우터 테스트"""

    def test_portfolio_endpoints_exist(self):
        """포트폴리오 엔드포인트 존재 확인"""
        from app.routers.portfolio import router

        route_paths = [route.path for route in router.routes]
        assert "/api/portfolio" in route_paths

    def test_holdings_endpoint_exists(self):
        """보유 종목 엔드포인트 존재 확인"""
        from app.routers.portfolio import router

        route_paths = [route.path for route in router.routes]
        assert "/api/portfolio/{portfolio_id}/holdings" in route_paths

    def test_transactions_endpoint_exists(self):
        """거래 내역 엔드포인트 존재 확인"""
        from app.routers.portfolio import router

        route_paths = [route.path for route in router.routes]
        assert "/api/portfolio/{portfolio_id}/transactions" in route_paths


class TestBrokerService:
    """브로커 서비스 테스트"""

    def test_paper_trading_is_default(self):
        """모의 투자가 기본값인지 확인"""
        from app.services.broker import get_broker, PaperTradingBroker

        broker = get_broker()
        assert isinstance(broker, PaperTradingBroker)

    def test_paper_trading_broker_type(self):
        """paper 브로커 유형 확인"""
        from app.services.broker import get_broker, PaperTradingBroker

        broker = get_broker(broker_type="paper", is_paper=True)
        assert isinstance(broker, PaperTradingBroker)

    def test_alpaca_broker_creation(self):
        """Alpaca 브로커 생성"""
        from app.services.broker import get_broker, AlpacaBroker

        broker = get_broker(broker_type="alpaca", is_paper=False)
        assert isinstance(broker, AlpacaBroker)
