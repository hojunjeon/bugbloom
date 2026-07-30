"""
브로커 인터페이스 및 구현
- Alpaca (모의 + 실전)
- Interactive Brokers
- 한국투자증권
- 모의 투자(Paper Trading)가 기본값
실전 거래는 명시적 설정 필요
"""
from abc import ABC, abstractmethod
from datetime import datetime
from typing import Optional, List, Dict, Any
import uuid

import httpx

from app.config import settings


class BrokerInterface(ABC):
    """추상 브로커 인터페이스"""

    @abstractmethod
    async def place_order(
        self,
        symbol: str,
        side: str,
        quantity: float,
        order_type: str = "market",
        limit_price: Optional[float] = None,
        stop_price: Optional[float] = None,
    ) -> Dict[str, Any]:
        """주문 실행"""
        pass

    @abstractmethod
    async def get_orders(self, status: Optional[str] = None) -> List[Dict[str, Any]]:
        """주문 내역 조회"""
        pass

    @abstractmethod
    async def cancel_order(self, order_id: str) -> Dict[str, Any]:
        """주문 취소"""
        pass

    @abstractmethod
    async def get_positions(self) -> List[Dict[str, Any]]:
        """보유 포지션 조회"""
        pass


class PaperTradingBroker(BrokerInterface):
    """
    모의 투자 브로커 (기본값)
    실제 API 호출 없이 주문을 시뮬레이션
    """

    def __init__(self):
        self.orders: List[Dict[str, Any]] = []
        self.positions: Dict[str, Dict[str, Any]] = {}

    async def place_order(
        self,
        symbol: str,
        side: str,
        quantity: float,
        order_type: str = "market",
        limit_price: Optional[float] = None,
        stop_price: Optional[float] = None,
    ) -> Dict[str, Any]:
        """모의 주문 실행"""
        order_id = str(uuid.uuid4())
        order = {
            "id": order_id,
            "symbol": symbol,
            "side": side,
            "quantity": quantity,
            "order_type": order_type,
            "limit_price": limit_price,
            "stop_price": stop_price,
            "status": "filled",  # 모의 투자에서는 즉시 체결
            "filled_quantity": quantity,
            "is_paper": True,
            "created_at": datetime.utcnow().isoformat(),
            "filled_at": datetime.utcnow().isoformat(),
        }
        self.orders.append(order)

        # 포지션 업데이트
        if symbol not in self.positions:
            self.positions[symbol] = {"symbol": symbol, "quantity": 0, "avg_cost": 0}

        pos = self.positions[symbol]
        if side == "buy":
            pos["quantity"] += quantity
        elif side == "sell":
            pos["quantity"] -= quantity

        return order

    async def get_orders(self, status: Optional[str] = None) -> List[Dict[str, Any]]:
        """모의 주문 내역"""
        if status:
            return [o for o in self.orders if o["status"] == status]
        return self.orders

    async def cancel_order(self, order_id: str) -> Dict[str, Any]:
        """모의 주문 취소"""
        for order in self.orders:
            if order["id"] == order_id and order["status"] == "pending":
                order["status"] = "cancelled"
                return order
        return {"error": "주문을 찾을 수 없거나 취소할 수 없습니다."}

    async def get_positions(self) -> List[Dict[str, Any]]:
        """모의 포지션 조회"""
        return [pos for pos in self.positions.values() if pos["quantity"] != 0]


class AlpacaBroker(BrokerInterface):
    """
    Alpaca 브로커 (모의 + 실전)
    기본적으로 paper-api.alpaca.markets 사용 (모의 투자)
    실전 거래는 명시적으로 base_url 변경 필요
    """

    def __init__(self, is_paper: bool = True):
        self.api_key = settings.ALPACA_API_KEY
        self.secret_key = settings.ALPACA_SECRET_KEY
        # 모의 투자가 기본값
        if is_paper:
            self.base_url = "https://paper-api.alpaca.markets"
        else:
            self.base_url = "https://api.alpaca.markets"
        self.is_paper = is_paper

    def _get_headers(self) -> Dict[str, str]:
        return {
            "APCA-API-KEY-ID": self.api_key or "",
            "APCA-API-SECRET-KEY": self.secret_key or "",
            "Content-Type": "application/json",
        }

    async def place_order(
        self,
        symbol: str,
        side: str,
        quantity: float,
        order_type: str = "market",
        limit_price: Optional[float] = None,
        stop_price: Optional[float] = None,
    ) -> Dict[str, Any]:
        """Alpaca 주문 실행"""
        if not self.api_key or not self.secret_key:
            return {
                "error": "Alpaca API 키가 설정되지 않았습니다.",
                "is_paper": self.is_paper,
            }

        try:
            order_data = {
                "symbol": symbol,
                "qty": str(quantity),
                "side": side,
                "type": order_type,
                "time_in_force": "day",
            }
            if limit_price:
                order_data["limit_price"] = str(limit_price)
            if stop_price:
                order_data["stop_price"] = str(stop_price)

            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.base_url}/v2/orders",
                    json=order_data,
                    headers=self._get_headers(),
                    timeout=10.0,
                )
                response.raise_for_status()
                data = response.json()
                return {
                    "id": data.get("id"),
                    "symbol": data.get("symbol"),
                    "side": data.get("side"),
                    "quantity": float(data.get("qty", 0)),
                    "order_type": data.get("type"),
                    "status": data.get("status"),
                    "is_paper": self.is_paper,
                    "created_at": data.get("created_at"),
                }
        except httpx.HTTPError as e:
            return {"error": f"Alpaca 주문 실패: {str(e)}", "is_paper": self.is_paper}

    async def get_orders(self, status: Optional[str] = None) -> List[Dict[str, Any]]:
        """Alpaca 주문 내역"""
        if not self.api_key:
            return []
        try:
            params = {}
            if status:
                params["status"] = status
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.base_url}/v2/orders",
                    params=params,
                    headers=self._get_headers(),
                    timeout=10.0,
                )
                response.raise_for_status()
                return response.json()
        except Exception:
            return []

    async def cancel_order(self, order_id: str) -> Dict[str, Any]:
        """Alpaca 주문 취소"""
        if not self.api_key:
            return {"error": "API 키가 설정되지 않았습니다."}
        try:
            async with httpx.AsyncClient() as client:
                response = await client.delete(
                    f"{self.base_url}/v2/orders/{order_id}",
                    headers=self._get_headers(),
                    timeout=10.0,
                )
                response.raise_for_status()
                return {"status": "cancelled", "order_id": order_id}
        except Exception as e:
            return {"error": f"주문 취소 실패: {str(e)}"}

    async def get_positions(self) -> List[Dict[str, Any]]:
        """Alpaca 포지션 조회"""
        if not self.api_key:
            return []
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.base_url}/v2/positions",
                    headers=self._get_headers(),
                    timeout=10.0,
                )
                response.raise_for_status()
                return response.json()
        except Exception:
            return []


class InteractiveBrokersBroker(BrokerInterface):
    """Interactive Brokers 브로커"""

    def __init__(self):
        self.account_id = settings.IB_ACCOUNT_ID
        self.gateway_url = settings.IB_GATEWAY_URL

    async def place_order(self, symbol: str, side: str, quantity: float,
                          order_type: str = "market", limit_price: Optional[float] = None,
                          stop_price: Optional[float] = None) -> Dict[str, Any]:
        if not self.account_id:
            return {"error": "IB 계정 ID가 설정되지 않았습니다."}
        # IB Gateway API 호출 구조
        return {"error": "IB 연동은 IB Gateway 실행이 필요합니다.", "is_paper": False}

    async def get_orders(self, status: Optional[str] = None) -> List[Dict[str, Any]]:
        return []

    async def cancel_order(self, order_id: str) -> Dict[str, Any]:
        return {"error": "IB Gateway 연결이 필요합니다."}

    async def get_positions(self) -> List[Dict[str, Any]]:
        return []


class KoreaInvestmentBroker(BrokerInterface):
    """한국투자증권 브로커"""

    def __init__(self):
        self.app_key = settings.KOREA_INVEST_APP_KEY
        self.app_secret = settings.KOREA_INVEST_APP_SECRET

    async def place_order(self, symbol: str, side: str, quantity: float,
                          order_type: str = "market", limit_price: Optional[float] = None,
                          stop_price: Optional[float] = None) -> Dict[str, Any]:
        if not self.app_key or not self.app_secret:
            return {"error": "한국투자증권 API 키가 설정되지 않았습니다."}
        return {"error": "한국투자증권 연동 준비 중입니다.", "is_paper": False}

    async def get_orders(self, status: Optional[str] = None) -> List[Dict[str, Any]]:
        return []

    async def cancel_order(self, order_id: str) -> Dict[str, Any]:
        return {"error": "한국투자증권 연동 준비 중입니다."}

    async def get_positions(self) -> List[Dict[str, Any]]:
        return []


# 모의 투자 브로커 싱글톤 인스턴스 (요청 간 상태 유지)
_paper_broker_instance: "PaperTradingBroker" = None


def get_broker(broker_type: str = "paper", is_paper: bool = True) -> BrokerInterface:
    """브로커 인스턴스 생성 팩토리"""
    global _paper_broker_instance
    if broker_type == "paper" or is_paper:
        if _paper_broker_instance is None:
            _paper_broker_instance = PaperTradingBroker()
        return _paper_broker_instance
    elif broker_type == "alpaca":
        return AlpacaBroker(is_paper=is_paper)
    elif broker_type == "interactive_brokers":
        return InteractiveBrokersBroker()
    elif broker_type == "korea_investment":
        return KoreaInvestmentBroker()
    else:
        # 기본값은 항상 모의 투자
        if _paper_broker_instance is None:
            _paper_broker_instance = PaperTradingBroker()
        return _paper_broker_instance
