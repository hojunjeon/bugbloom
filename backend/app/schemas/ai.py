"""
AI 어시스턴트 관련 스키마
"""
from typing import Optional, List

from pydantic import BaseModel, Field


class AIAnalyzeRequest(BaseModel):
    """AI 분석 요청"""
    symbol: str = Field(..., description="분석할 종목 코드")
    analysis_type: str = Field("general", description="분석 유형: general, technical, fundamental")


class AIAnalyzeResponse(BaseModel):
    """AI 분석 응답 (항상 한국어)"""
    symbol: str
    analysis: str  # 한국어 분석 결과
    analysis_type: str
    confidence: Optional[float] = None
    source: str = "rule_based"  # 'gemini' or 'rule_based'


class AISummarizeRequest(BaseModel):
    """AI 요약 요청"""
    text: str = Field(..., description="요약할 텍스트")
    context: Optional[str] = Field(None, description="추가 컨텍스트")


class AISummarizeResponse(BaseModel):
    """AI 요약 응답 (항상 한국어)"""
    summary: str  # 한국어 요약
    key_points: List[str] = []
    source: str = "rule_based"


class AIChatRequest(BaseModel):
    """AI 채팅 요청"""
    message: str = Field(..., description="사용자 메시지")
    conversation_id: Optional[str] = Field(None, description="대화 ID")


class AIChatResponse(BaseModel):
    """AI 채팅 응답 (항상 한국어)"""
    response: str  # 한국어 응답
    conversation_id: str
    source: str = "rule_based"
