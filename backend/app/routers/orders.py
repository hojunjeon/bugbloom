"""
주문 라우터 - 주문 실행 및 내역 조회
모의 투자(Paper Trading)가 기본값, 실전 거래는 명시적 설정 필요
"""
from fastapi import APIRouter, Depends, Query, HTTPException

from app.services.broker import get_broker
from app.schemas.orders import (
    OrderCreateRequest,
    OrderResponse,
    OrderHistoryResponse,
)
from app.routers.auth import get_current_user_dependency
from app.models.user import User

router = APIRouter(prefix="/api/orders", tags=["주문"])


@router.post("", response_model=OrderResponse)
async def place_order(
    request: OrderCreateRequest,
    current_user: User = Depends(get_current_user_dependency),
):
    """
    주문 실행
    - is_paper=True (기본값): 모의 투자 주문
    - is_paper=False: 실전 거래 (명시적 설정 필요)
    """
    broker = get_broker(broker_type="paper" if request.is_paper else "alpaca", is_paper=request.is_paper)

    result = await broker.place_order(
        symbol=request.symbol.upper(),
        side=request.side.value,
        quantity=request.quantity,
        order_type=request.order_type.value,
        limit_price=request.limit_price,
        stop_price=request.stop_price,
    )

    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])

    return OrderResponse(
        id=result.get("id", ""),
        symbol=result.get("symbol", request.symbol),
        side=result.get("side", request.side.value),
        order_type=result.get("order_type", request.order_type.value),
        quantity=result.get("quantity", request.quantity),
        filled_quantity=result.get("filled_quantity", 0),
        limit_price=request.limit_price,
        stop_price=request.stop_price,
        status=result.get("status", "pending"),
        is_paper=result.get("is_paper", request.is_paper),
        created_at=result.get("created_at", "2024-01-01T00:00:00"),
        filled_at=result.get("filled_at"),
    )


@router.get("", response_model=OrderHistoryResponse)
async def get_orders(
    is_paper: bool = Query(True, description="모의 투자 주문 조회 (기본: True)"),
    status: str = Query(None, description="주문 상태 필터"),
    current_user: User = Depends(get_current_user_dependency),
):
    """주문 목록 조회"""
    broker = get_broker(broker_type="paper" if is_paper else "alpaca", is_paper=is_paper)
    orders = await broker.get_orders(status=status)

    order_responses = []
    for order in orders:
        order_responses.append(
            OrderResponse(
                id=order.get("id", ""),
                symbol=order.get("symbol", ""),
                side=order.get("side", ""),
                order_type=order.get("order_type", "market"),
                quantity=order.get("quantity", 0),
                filled_quantity=order.get("filled_quantity", 0),
                status=order.get("status", ""),
                is_paper=order.get("is_paper", is_paper),
                created_at=order.get("created_at", "2024-01-01T00:00:00"),
                filled_at=order.get("filled_at"),
            )
        )

    return OrderHistoryResponse(orders=order_responses, total=len(order_responses))


@router.get("/history", response_model=OrderHistoryResponse)
async def get_order_history(
    is_paper: bool = Query(True, description="모의 투자 주문 조회 (기본: True)"),
    status: str = Query(None, description="주문 상태 필터"),
    current_user: User = Depends(get_current_user_dependency),
):
    """주문 내역 조회"""
    broker = get_broker(broker_type="paper" if is_paper else "alpaca", is_paper=is_paper)
    orders = await broker.get_orders(status=status)

    order_responses = []
    for order in orders:
        order_responses.append(
            OrderResponse(
                id=order.get("id", ""),
                symbol=order.get("symbol", ""),
                side=order.get("side", ""),
                order_type=order.get("order_type", "market"),
                quantity=order.get("quantity", 0),
                filled_quantity=order.get("filled_quantity", 0),
                status=order.get("status", ""),
                is_paper=order.get("is_paper", is_paper),
                created_at=order.get("created_at", "2024-01-01T00:00:00"),
                filled_at=order.get("filled_at"),
            )
        )

    return OrderHistoryResponse(orders=order_responses, total=len(order_responses))


@router.delete("/{order_id}")
async def cancel_order(
    order_id: str,
    is_paper: bool = Query(True, description="모의 투자 여부"),
    current_user: User = Depends(get_current_user_dependency),
):
    """주문 취소"""
    broker = get_broker(broker_type="paper" if is_paper else "alpaca", is_paper=is_paper)
    result = await broker.cancel_order(order_id)

    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])

    return {"message": "주문이 취소되었습니다.", "order_id": order_id, "status": "cancelled"}
