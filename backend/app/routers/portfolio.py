"""
포트폴리오 라우터 - CRUD, 보유 종목, 거래 내역, 브로커 동기화
"""
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db
from app.models.portfolio import Portfolio, Holding, Transaction
from app.models.user import User
from app.schemas.portfolio import (
    PortfolioCreate,
    PortfolioUpdate,
    PortfolioResponse,
    PortfolioListResponse,
    HoldingCreate,
    HoldingResponse,
    TransactionCreate,
    TransactionResponse,
)
from app.routers.auth import get_current_user_dependency

router = APIRouter(prefix="/api/portfolio", tags=["포트폴리오"])


@router.get("", response_model=PortfolioListResponse)
async def list_portfolios(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user_dependency),
):
    """포트폴리오 목록 조회"""
    result = await db.execute(
        select(Portfolio).where(Portfolio.user_id == current_user.id)
    )
    portfolios = result.scalars().all()
    return PortfolioListResponse(
        portfolios=[PortfolioResponse.model_validate(p) for p in portfolios],
        total=len(portfolios),
    )


@router.get("/holdings")
async def get_all_holdings(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user_dependency),
):
    """모든 포트폴리오의 보유 종목 조회"""
    result = await db.execute(
        select(Portfolio).where(Portfolio.user_id == current_user.id)
    )
    portfolios = result.scalars().all()
    all_holdings = []
    for portfolio in portfolios:
        holdings_result = await db.execute(
            select(Holding).where(Holding.portfolio_id == portfolio.id)
        )
        holdings = holdings_result.scalars().all()
        for h in holdings:
            all_holdings.append({
                "symbol": h.symbol,
                "quantity": h.quantity,
                "avg_cost": h.avg_cost,
                "currency": h.currency,
                "portfolio_id": portfolio.id,
                "portfolio_name": portfolio.name,
            })
    return {"holdings": all_holdings, "total": len(all_holdings)}


@router.get("/performance")
async def get_performance(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user_dependency),
):
    """포트폴리오 성과 요약 조회"""
    result = await db.execute(
        select(Portfolio).where(Portfolio.user_id == current_user.id)
    )
    portfolios = result.scalars().all()
    total_value = 0.0
    total_cost = 0.0

    for portfolio in portfolios:
        holdings_result = await db.execute(
            select(Holding).where(Holding.portfolio_id == portfolio.id)
        )
        holdings = holdings_result.scalars().all()
        for h in holdings:
            cost = (h.avg_cost or 0) * (h.quantity or 0)
            total_cost += cost
            # Current value would require market data; use cost as placeholder
            total_value += cost

    return {
        "total_value": total_value,
        "total_cost": total_cost,
        "total_pnl": total_value - total_cost,
        "total_pnl_percent": ((total_value - total_cost) / total_cost * 100) if total_cost > 0 else 0,
        "data_status": "unavailable",
    }


@router.post("", response_model=PortfolioResponse, status_code=status.HTTP_201_CREATED)
async def create_portfolio(
    request: PortfolioCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user_dependency),
):
    """포트폴리오 생성"""
    portfolio = Portfolio(
        user_id=current_user.id,
        name=request.name,
        description=request.description,
        broker_type=request.broker_type,
        is_paper=request.is_paper,
    )
    db.add(portfolio)
    await db.flush()
    await db.refresh(portfolio)
    return PortfolioResponse.model_validate(portfolio)


@router.get("/{portfolio_id}", response_model=PortfolioResponse)
async def get_portfolio(
    portfolio_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user_dependency),
):
    """포트폴리오 상세 조회"""
    result = await db.execute(
        select(Portfolio).where(
            Portfolio.id == portfolio_id,
            Portfolio.user_id == current_user.id,
        )
    )
    portfolio = result.scalar_one_or_none()
    if not portfolio:
        raise HTTPException(status_code=404, detail="포트폴리오를 찾을 수 없습니다.")
    return PortfolioResponse.model_validate(portfolio)


@router.put("/{portfolio_id}", response_model=PortfolioResponse)
async def update_portfolio(
    portfolio_id: int,
    request: PortfolioUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user_dependency),
):
    """포트폴리오 수정"""
    result = await db.execute(
        select(Portfolio).where(
            Portfolio.id == portfolio_id,
            Portfolio.user_id == current_user.id,
        )
    )
    portfolio = result.scalar_one_or_none()
    if not portfolio:
        raise HTTPException(status_code=404, detail="포트폴리오를 찾을 수 없습니다.")

    if request.name is not None:
        portfolio.name = request.name
    if request.description is not None:
        portfolio.description = request.description

    await db.flush()
    await db.refresh(portfolio)
    return PortfolioResponse.model_validate(portfolio)


@router.delete("/{portfolio_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_portfolio(
    portfolio_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user_dependency),
):
    """포트폴리오 삭제"""
    result = await db.execute(
        select(Portfolio).where(
            Portfolio.id == portfolio_id,
            Portfolio.user_id == current_user.id,
        )
    )
    portfolio = result.scalar_one_or_none()
    if not portfolio:
        raise HTTPException(status_code=404, detail="포트폴리오를 찾을 수 없습니다.")
    await db.delete(portfolio)


@router.post("/{portfolio_id}/holdings", response_model=HoldingResponse, status_code=status.HTTP_201_CREATED)
async def add_holding(
    portfolio_id: int,
    request: HoldingCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user_dependency),
):
    """보유 종목 추가 (수동 입력)"""
    result = await db.execute(
        select(Portfolio).where(
            Portfolio.id == portfolio_id,
            Portfolio.user_id == current_user.id,
        )
    )
    portfolio = result.scalar_one_or_none()
    if not portfolio:
        raise HTTPException(status_code=404, detail="포트폴리오를 찾을 수 없습니다.")

    holding = Holding(
        portfolio_id=portfolio_id,
        symbol=request.symbol.upper(),
        quantity=request.quantity,
        avg_cost=request.avg_cost,
        currency=request.currency,
    )
    db.add(holding)
    await db.flush()
    await db.refresh(holding)
    return HoldingResponse.model_validate(holding)


@router.post("/{portfolio_id}/transactions", response_model=TransactionResponse, status_code=status.HTTP_201_CREATED)
async def add_transaction(
    portfolio_id: int,
    request: TransactionCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user_dependency),
):
    """거래 내역 추가"""
    result = await db.execute(
        select(Portfolio).where(
            Portfolio.id == portfolio_id,
            Portfolio.user_id == current_user.id,
        )
    )
    portfolio = result.scalar_one_or_none()
    if not portfolio:
        raise HTTPException(status_code=404, detail="포트폴리오를 찾을 수 없습니다.")

    transaction = Transaction(
        portfolio_id=portfolio_id,
        transaction_type=request.transaction_type,
        symbol=request.symbol.upper(),
        quantity=request.quantity,
        price=request.price,
        currency=request.currency,
        fee=request.fee,
        note=request.note,
    )
    db.add(transaction)
    await db.flush()
    await db.refresh(transaction)
    return TransactionResponse.model_validate(transaction)


@router.post("/{portfolio_id}/sync")
async def sync_portfolio(
    portfolio_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user_dependency),
):
    """브로커 동기화 (브로커 API에서 포트폴리오 데이터 가져오기)"""
    result = await db.execute(
        select(Portfolio).where(
            Portfolio.id == portfolio_id,
            Portfolio.user_id == current_user.id,
        )
    )
    portfolio = result.scalar_one_or_none()
    if not portfolio:
        raise HTTPException(status_code=404, detail="포트폴리오를 찾을 수 없습니다.")

    if portfolio.broker_type == "manual":
        raise HTTPException(
            status_code=400,
            detail="수동 포트폴리오는 동기화할 수 없습니다. 브로커 연동이 필요합니다.",
        )

    # 브로커 API를 사용한 동기화 로직
    from app.services.broker import get_broker
    broker = get_broker(portfolio.broker_type, is_paper=portfolio.is_paper)
    positions = await broker.get_positions()

    return {
        "message": "동기화가 완료되었습니다.",
        "portfolio_id": portfolio_id,
        "synced_positions": len(positions),
    }
