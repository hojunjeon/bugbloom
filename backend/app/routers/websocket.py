"""
WebSocket 라우터 - 실시간 시세 스트리밍
프론트엔드와 백엔드 메시지 형식 모두 지원
"""
import asyncio
import json
from typing import Set, Dict

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.services.market_data import market_data_service

router = APIRouter(tags=["WebSocket"])


class ConnectionManager:
    """WebSocket 연결 관리자"""

    def __init__(self):
        self.active_connections: Set[WebSocket] = set()
        self.subscriptions: Dict[WebSocket, Set[str]] = {}

    async def connect(self, websocket: WebSocket):
        """클라이언트 연결"""
        await websocket.accept()
        self.active_connections.add(websocket)
        self.subscriptions[websocket] = set()

    def disconnect(self, websocket: WebSocket):
        """클라이언트 연결 해제"""
        self.active_connections.discard(websocket)
        self.subscriptions.pop(websocket, None)

    async def send_message(self, websocket: WebSocket, message: dict):
        """개별 클라이언트에 메시지 전송"""
        await websocket.send_text(json.dumps(message, default=str))

    async def broadcast(self, message: dict, symbol: str):
        """구독 중인 모든 클라이언트에게 메시지 브로드캐스트"""
        disconnected = set()
        for connection in self.active_connections:
            if symbol in self.subscriptions.get(connection, set()):
                try:
                    await self.send_message(connection, message)
                except Exception:
                    disconnected.add(connection)

        # 끊어진 연결 정리
        for conn in disconnected:
            self.disconnect(conn)

    def subscribe(self, websocket: WebSocket, symbols: list):
        """종목 구독"""
        if websocket in self.subscriptions:
            self.subscriptions[websocket].update(symbols)

    def unsubscribe(self, websocket: WebSocket, symbols: list):
        """종목 구독 해제"""
        if websocket in self.subscriptions:
            self.subscriptions[websocket] -= set(symbols)


manager = ConnectionManager()


def _parse_client_message(message: dict) -> tuple:
    """
    클라이언트 메시지 파싱 - 두 가지 형식 모두 지원
    형식 1 (백엔드 네이티브): {"action": "subscribe", "symbols": ["AAPL"]}
    형식 2 (프론트엔드):      {"type": "subscribe", "data": {"symbol": "AAPL"}}
    """
    # 형식 2: 프론트엔드 형식 (type + data)
    if "type" in message and "action" not in message:
        action = message.get("type", "")
        data = message.get("data", {})
        if isinstance(data, dict) and "symbol" in data:
            symbols = [data["symbol"]]
        elif isinstance(data, dict) and "symbols" in data:
            symbols = data["symbols"]
        else:
            symbols = []
        return action, symbols

    # 형식 1: 백엔드 네이티브 형식 (action + symbols)
    action = message.get("action", "")
    symbols = message.get("symbols", [])
    return action, symbols


@router.websocket("/ws/market")
async def websocket_market_endpoint(websocket: WebSocket):
    """
    실시간 시장 데이터 WebSocket 엔드포인트

    클라이언트 메시지 (두 형식 모두 지원):
    - 형식 1: {"action": "subscribe", "symbols": ["AAPL", "GOOGL"]}
    - 형식 2: {"type": "subscribe", "data": {"symbol": "AAPL"}}
    - 구독 해제: {"action": "unsubscribe", "symbols": ["AAPL"]} 또는 {"type": "unsubscribe", "data": {"symbol": "AAPL"}}
    - 핑: {"action": "ping"} 또는 {"type": "ping"}

    서버 응답:
    - 시세: {"type": "price_update", "data": {...}}
    - 확인: {"type": "ack", "action": "...", "symbols": [...]}
    - 퐁: {"type": "pong"}
    """
    await manager.connect(websocket)

    try:
        # 시세 업데이트 태스크
        update_task = asyncio.create_task(_send_updates(websocket))

        while True:
            data = await websocket.receive_text()
            message = json.loads(data)
            action, symbols = _parse_client_message(message)

            if action == "subscribe":
                symbols = [s.upper() for s in symbols]
                manager.subscribe(websocket, symbols)
                await manager.send_message(websocket, {
                    "type": "ack",
                    "action": "subscribe",
                    "symbols": symbols,
                })

            elif action == "unsubscribe":
                symbols = [s.upper() for s in symbols]
                manager.unsubscribe(websocket, symbols)
                await manager.send_message(websocket, {
                    "type": "ack",
                    "action": "unsubscribe",
                    "symbols": symbols,
                })

            elif action == "ping":
                await manager.send_message(websocket, {"type": "pong"})

    except WebSocketDisconnect:
        pass
    except Exception:
        pass
    finally:
        update_task.cancel()
        manager.disconnect(websocket)


@router.websocket("/ws")
async def websocket_generic_endpoint(websocket: WebSocket):
    """
    일반 WebSocket 엔드포인트 (프론트엔드 호환)
    /ws 경로로 접속하는 프론트엔드를 /ws/market과 동일하게 처리
    """
    await websocket_market_endpoint(websocket)


async def _send_updates(websocket: WebSocket):
    """구독 중인 종목의 시세 업데이트 주기적 전송"""
    while True:
        try:
            subscribed_symbols = manager.subscriptions.get(websocket, set())
            for symbol in list(subscribed_symbols):
                try:
                    quote = await market_data_service.get_quote(symbol)
                    # "price_update" 타입으로 전송 (프론트엔드가 기대하는 형식)
                    await manager.send_message(websocket, {
                        "type": "price_update",
                        "data": quote,
                    })
                except Exception:
                    pass

            # 5초 간격으로 업데이트
            await asyncio.sleep(5)
        except asyncio.CancelledError:
            break
        except Exception:
            await asyncio.sleep(5)
