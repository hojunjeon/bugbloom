"""
AI 어시스턴트 라우터 - 분석, 요약, 채팅
"""
from fastapi import APIRouter

from app.services.ai_assistant import ai_assistant_service
from app.schemas.ai import (
    AIAnalyzeRequest,
    AIAnalyzeResponse,
    AISummarizeRequest,
    AISummarizeResponse,
    AIChatRequest,
    AIChatResponse,
)

router = APIRouter(prefix="/api/ai", tags=["AI 어시스턴트"])


@router.post("/analyze", response_model=AIAnalyzeResponse)
async def analyze(request: AIAnalyzeRequest):
    """종목 AI 분석 (한국어 응답) - POST"""
    result = await ai_assistant_service.analyze(
        symbol=request.symbol,
        analysis_type=request.analysis_type,
    )
    return AIAnalyzeResponse(
        symbol=result["symbol"],
        analysis=result["analysis"],
        analysis_type=result["analysis_type"],
        confidence=result.get("confidence"),
        source=result["source"],
    )


@router.get("/analyze/{symbol}", response_model=AIAnalyzeResponse)
async def analyze_by_symbol(symbol: str, analysis_type: str = "general"):
    """종목 AI 분석 (한국어 응답) - GET (프론트엔드 호환)"""
    result = await ai_assistant_service.analyze(
        symbol=symbol.upper(),
        analysis_type=analysis_type,
    )
    return AIAnalyzeResponse(
        symbol=result["symbol"],
        analysis=result["analysis"],
        analysis_type=result["analysis_type"],
        confidence=result.get("confidence"),
        source=result["source"],
    )


@router.post("/summarize", response_model=AISummarizeResponse)
async def summarize(request: AISummarizeRequest):
    """텍스트 AI 요약 (한국어 응답)"""
    result = await ai_assistant_service.summarize(
        text=request.text,
        context=request.context,
    )
    return AISummarizeResponse(
        summary=result["summary"],
        key_points=result.get("key_points", []),
        source=result["source"],
    )


@router.post("/chat", response_model=AIChatResponse)
async def chat(request: AIChatRequest):
    """AI 대화 (한국어 응답)"""
    result = await ai_assistant_service.chat(
        message=request.message,
        conversation_id=request.conversation_id,
    )
    return AIChatResponse(
        response=result["response"],
        conversation_id=result["conversation_id"],
        source=result["source"],
    )
