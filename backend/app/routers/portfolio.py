"""
포트폴리오 라우터 - CRUD, 보유 종목, 거래 내역, 브로커 동기화
"""
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db
from app.models.portfolio import Portfolio, Holding, Transaction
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

router = APIRouter(prefix="/api/portfolio", tags=["포트폴리오"])


@router.get("", response_model=PortfolioListResponse)
async def list_portfolios(db: AsyncSession = Depends(get_db)):
    """포트폴리오 목록 조회"""
    # TODO: 현재 사용자 기반 필터링 (인증 연동 후)
    result = await db.execute(select(Portfolio))
    portfolios = result.scalars().all()
    return PortfolioListResponse(
        portfolios=[PortfolioResponse.model_validate(p) for p in portfolios],
        total=len(portfolios),
    )


@router.post("", response_model=PortfolioResponse, status_code=status.HTTP_201_CREATED)
async def create_portfolio(request: PortfolioCreate, db: AsyncSession = Depends(get_db)):
    """포트폴리오 생성"""
    portfolio = Portfolio(
        user_id=1,  # TODO: 현재 사용자 ID (인증 연동 후)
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
async def get_portfolio(portfolio_id: int, db: AsyncSession = Depends(get_db)):
    """포트폴리오 상세 조회"""
    result = await db.execute(select(Portfolio).where(Portfolio.id == portfolio_id))
    portfolio = result.scalar_one_or_none()
    if not portfolio:
        raise HTTPException(status_code=404, detail="포트폴리오를 찾을 수 없습니다.")
    return PortfolioResponse.model_validate(portfolio)


@router.put("/{portfolio_id}", response_model=PortfolioResponse)
async def update_portfolio(
    portfolio_id: int, request: PortfolioUpdate, db: AsyncSession = Depends(get_db)
):
    """포트폴리오 수정"""
    result = await db.execute(select(Portfolio).where(Portfolio.id == portfolio_id))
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
async def delete_portfolio(portfolio_id: int, db: AsyncSession = Depends(get_db)):
    """포트폴리오 삭제"""
    result = await db.execute(select(Portfolio).where(Portfolio.id == portfolio_id))
    portfolio = result.scalar_one_or_none()
    if not portfolio:
        raise HTTPException(status_code=404, detail="포트폴리오를 찾을 수 없습니다.")
    await db.delete(portfolio)


@router.post("/{portfolio_id}/holdings", response_model=HoldingResponse, status_code=status.HTTP_201_CREATED)
async def add_holding(
    portfolio_id: int, request: HoldingCreate, db: AsyncSession = Depends(get_db)
):
    """보유 종목 추가 (수동 입력)"""
    result = await db.execute(select(Portfolio).where(Portfolio.id == portfolio_id))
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
    portfolio_id: int, request: TransactionCreate, db: AsyncSession = Depends(get_db)
):
    """거래 내역 추가"""
    result = await db.execute(select(Portfolio).where(Portfolio.id == portfolio_id))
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
async def sync_portfolio(portfolio_id: int, db: AsyncSession = Depends(get_db)):
    """브로커 동기화 (브로커 API에서 포트폴리오 데이터 가져오기)"""
    result = await db.execute(select(Portfolio).where(Portfolio.id == portfolio_id))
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
