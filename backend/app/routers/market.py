"""
시장 데이터 라우터 - 시세, 과거 데이터, 지수, 환율, 원자재, 금리
"""
from typing import List, Optional

from fastapi import APIRouter, Query

from app.services.market_data import market_data_service
from app.schemas.market import (
    QuoteResponse,
    BatchQuoteResponse,
    HistoryResponse,
    IndexData,
    ForexRate,
    CommodityData,
    InterestRateData,
    DataStatus,
)

router = APIRouter(prefix="/api/market", tags=["시장 데이터"])


@router.get("/quote/{symbol}", response_model=QuoteResponse)
async def get_quote(symbol: str):
    """종목 시세 조회"""
    data = await market_data_service.get_quote(symbol.upper())
    return QuoteResponse(
        symbol=data.get("symbol", symbol),
        price=data.get("price"),
        change=data.get("change"),
        change_percent=data.get("change_percent"),
        volume=data.get("volume"),
        high=data.get("high"),
        low=data.get("low"),
        open=data.get("open"),
        previous_close=data.get("previous_close"),
        data_status=DataStatus(data.get("data_status", "unavailable")),
        provider=data.get("provider"),
    )


@router.get("/quotes", response_model=BatchQuoteResponse)
async def get_batch_quotes(symbols: str = Query(..., description="쉼표로 구분된 종목 코드")):
    """여러 종목 시세 일괄 조회"""
    symbol_list = [s.strip().upper() for s in symbols.split(",") if s.strip()]
    data = await market_data_service.get_batch_quotes(symbol_list)
    quotes = [
        QuoteResponse(
            symbol=q.get("symbol", ""),
            price=q.get("price"),
            change=q.get("change"),
            change_percent=q.get("change_percent"),
            volume=q.get("volume"),
            data_status=DataStatus(q.get("data_status", "unavailable")),
            provider=q.get("provider"),
        )
        for q in data.get("quotes", [])
    ]
    return BatchQuoteResponse(
        quotes=quotes,
        data_status=DataStatus(data.get("data_status", "unavailable")),
    )


@router.get("/history/{symbol}", response_model=HistoryResponse)
async def get_history(symbol: str, period: str = Query("1M", description="기간: 1D, 1W, 1M, 3M, 1Y")):
    """과거 가격 데이터 조회"""
    data = await market_data_service.get_history(symbol.upper(), period)
    return HistoryResponse(
        symbol=data.get("symbol", symbol),
        period=data.get("period", period),
        data=data.get("data", []),
        data_status=DataStatus(data.get("data_status", "unavailable")),
    )


@router.get("/chart/{symbol}", response_model=HistoryResponse)
async def get_chart(
    symbol: str,
    period: str = Query("1M", description="기간: 1D, 1W, 1M, 3M, 1Y"),
    interval: str = Query("1D", description="간격: 1D, 1W, 1M"),
):
    """차트 데이터 조회 (history 엔드포인트 래핑)"""
    data = await market_data_service.get_history(symbol.upper(), period)
    return HistoryResponse(
        symbol=data.get("symbol", symbol),
        period=data.get("period", period),
        data=data.get("data", []),
        data_status=DataStatus(data.get("data_status", "unavailable")),
    )


@router.get("/search")
async def search_symbols(q: str = Query(..., description="검색 키워드")):
    """종목 검색"""
    # 기본 검색 구현 - 심볼이나 이름으로 검색
    results = await market_data_service.search_symbols(q)
    return {"query": q, "results": results, "total": len(results)}


@router.get("/indices", response_model=List[IndexData])
async def get_indices():
    """주요 지수 데이터"""
    data = await market_data_service.get_indices()
    return [
        IndexData(
            symbol=d.get("symbol", ""),
            name=d.get("name", ""),
            value=d.get("value"),
            change=d.get("change"),
            change_percent=d.get("change_percent"),
            data_status=DataStatus(d.get("data_status", "unavailable")),
        )
        for d in data
    ]


@router.get("/forex", response_model=List[ForexRate])
async def get_forex():
    """환율 데이터"""
    data = await market_data_service.get_forex()
    return [
        ForexRate(
            pair=d.get("pair", ""),
            rate=d.get("rate"),
            change=d.get("change"),
            data_status=DataStatus(d.get("data_status", "unavailable")),
        )
        for d in data
    ]


@router.get("/commodities", response_model=List[CommodityData])
async def get_commodities():
    """원자재 데이터"""
    data = await market_data_service.get_commodities()
    return [
        CommodityData(
            name=d.get("name", ""),
            symbol=d.get("symbol", ""),
            price=d.get("price"),
            change=d.get("change"),
            unit=d.get("unit", "USD"),
            data_status=DataStatus(d.get("data_status", "unavailable")),
        )
        for d in data
    ]


@router.get("/rates", response_model=List[InterestRateData])
async def get_rates():
    """금리 데이터"""
    data = await market_data_service.get_rates()
    return [
        InterestRateData(
            name=d.get("name", ""),
            rate=d.get("rate"),
            change=d.get("change"),
            data_status=DataStatus(d.get("data_status", "unavailable")),
        )
        for d in data
    ]
