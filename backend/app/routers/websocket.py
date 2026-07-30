"""
WebSocket 라우터 - 실시간 시세 스트리밍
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


@router.websocket("/ws/market")
async def websocket_market_endpoint(websocket: WebSocket):
    """
    실시간 시장 데이터 WebSocket 엔드포인트

    클라이언트 메시지 형식:
    - 구독: {"action": "subscribe", "symbols": ["AAPL", "GOOGL"]}
    - 구독 해제: {"action": "unsubscribe", "symbols": ["AAPL"]}
    - 핑: {"action": "ping"}

    서버 응답:
    - 시세: {"type": "quote", "data": {...}}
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
            action = message.get("action", "")

            if action == "subscribe":
                symbols = message.get("symbols", [])
                symbols = [s.upper() for s in symbols]
                manager.subscribe(websocket, symbols)
                await manager.send_message(websocket, {
                    "type": "ack",
                    "action": "subscribe",
                    "symbols": symbols,
                })

            elif action == "unsubscribe":
                symbols = message.get("symbols", [])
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


async def _send_updates(websocket: WebSocket):
    """구독 중인 종목의 시세 업데이트 주기적 전송"""
    while True:
        try:
            subscribed_symbols = manager.subscriptions.get(websocket, set())
            for symbol in list(subscribed_symbols):
                try:
                    quote = await market_data_service.get_quote(symbol)
                    await manager.send_message(websocket, {
                        "type": "quote",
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
