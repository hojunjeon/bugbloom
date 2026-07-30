"""
AI 어시스턴트 서비스 - Gemini API 통합
API 키가 없으면 규칙 기반 한국어 요약으로 폴백
항상 한국어로 응답
"""
from typing import Optional, List, Dict, Any
import uuid

import httpx

from app.config import settings


class AIAssistantService:
    """AI 어시스턴트 서비스 - Gemini 또는 규칙 기반 한국어 요약"""

    def __init__(self):
        self.api_key = settings.GEMINI_API_KEY
        self.api_url = "https://generativelanguage.googleapis.com/v1/models/gemini-pro:generateContent"

    @property
    def is_gemini_available(self) -> bool:
        """Gemini API 사용 가능 여부"""
        return self.api_key is not None and len(self.api_key) > 0

    async def analyze(self, symbol: str, analysis_type: str = "general") -> Dict[str, Any]:
        """종목 분석"""
        if self.is_gemini_available:
            return await self._analyze_with_gemini(symbol, analysis_type)
        return self._analyze_rule_based(symbol, analysis_type)

    async def summarize(self, text: str, context: Optional[str] = None) -> Dict[str, Any]:
        """텍스트 요약"""
        if self.is_gemini_available:
            return await self._summarize_with_gemini(text, context)
        return self._summarize_rule_based(text, context)

    async def chat(self, message: str, conversation_id: Optional[str] = None) -> Dict[str, Any]:
        """대화형 AI"""
        if not conversation_id:
            conversation_id = str(uuid.uuid4())

        if self.is_gemini_available:
            return await self._chat_with_gemini(message, conversation_id)
        return self._chat_rule_based(message, conversation_id)

    # --- Gemini API 통합 ---

    async def _analyze_with_gemini(self, symbol: str, analysis_type: str) -> Dict[str, Any]:
        """Gemini API를 사용한 종목 분석"""
        prompt = (
            f"당신은 한국어로 응답하는 금융 분석 AI입니다. "
            f"종목 코드 '{symbol}'에 대한 '{analysis_type}' 분석을 제공해 주세요. "
            f"분석 유형: general(일반), technical(기술적), fundamental(기본적 분석). "
            f"한국어로 간결하게 분석해 주세요."
        )
        try:
            response_text = await self._call_gemini(prompt)
            return {
                "symbol": symbol,
                "analysis": response_text,
                "analysis_type": analysis_type,
                "confidence": None,
                "source": "gemini",
            }
        except Exception:
            return self._analyze_rule_based(symbol, analysis_type)

    async def _summarize_with_gemini(self, text: str, context: Optional[str]) -> Dict[str, Any]:
        """Gemini API를 사용한 텍스트 요약"""
        prompt = f"다음 텍스트를 한국어로 간결하게 요약하고, 핵심 포인트를 항목별로 정리해 주세요:\n\n{text}"
        if context:
            prompt += f"\n\n추가 컨텍스트: {context}"

        try:
            response_text = await self._call_gemini(prompt)
            lines = response_text.split("\n")
            summary = lines[0] if lines else response_text
            key_points = [l.strip("- ") for l in lines[1:] if l.strip()]
            return {
                "summary": summary,
                "key_points": key_points,
                "source": "gemini",
            }
        except Exception:
            return self._summarize_rule_based(text, context)

    async def _chat_with_gemini(self, message: str, conversation_id: str) -> Dict[str, Any]:
        """Gemini API를 사용한 대화"""
        prompt = (
            f"당신은 한국어로 응답하는 금융 전문 AI 어시스턴트입니다. "
            f"사용자의 질문에 친절하고 전문적으로 답변해 주세요.\n\n"
            f"사용자: {message}"
        )
        try:
            response_text = await self._call_gemini(prompt)
            return {
                "response": response_text,
                "conversation_id": conversation_id,
                "source": "gemini",
            }
        except Exception:
            return self._chat_rule_based(message, conversation_id)

    async def _call_gemini(self, prompt: str) -> str:
        """Gemini API 호출"""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.api_url}?key={self.api_key}",
                json={
                    "contents": [{"parts": [{"text": prompt}]}],
                },
                timeout=30.0,
            )
            response.raise_for_status()
            data = response.json()
            candidates = data.get("candidates", [])
            if candidates:
                content = candidates[0].get("content", {})
                parts = content.get("parts", [])
                if parts:
                    return parts[0].get("text", "")
        raise Exception("Gemini API 응답 없음")

    # --- 규칙 기반 한국어 요약 (폴백) ---

    def _analyze_rule_based(self, symbol: str, analysis_type: str) -> Dict[str, Any]:
        """규칙 기반 종목 분석 (API 키 없을 때 폴백)"""
        analysis_templates = {
            "general": (
                f"{symbol} 종목에 대한 일반 분석입니다. "
                f"현재 시장 데이터를 확인하여 투자 판단에 참고하시기 바랍니다. "
                f"AI 분석을 위해 GEMINI_API_KEY를 설정하시면 더 상세한 분석을 제공합니다."
            ),
            "technical": (
                f"{symbol} 종목의 기술적 분석입니다. "
                f"차트 패턴, 이동평균선, 거래량 분석을 위해 GEMINI_API_KEY 설정을 권장합니다. "
                f"현재는 기본 규칙 기반 분석만 제공됩니다."
            ),
            "fundamental": (
                f"{symbol} 종목의 기본적 분석입니다. "
                f"재무제표, PER, PBR 등의 상세 분석을 위해 GEMINI_API_KEY 설정을 권장합니다. "
                f"현재는 기본 규칙 기반 분석만 제공됩니다."
            ),
        }

        return {
            "symbol": symbol,
            "analysis": analysis_templates.get(analysis_type, analysis_templates["general"]),
            "analysis_type": analysis_type,
            "confidence": None,
            "source": "rule_based",
        }

    def _summarize_rule_based(self, text: str, context: Optional[str]) -> Dict[str, Any]:
        """규칙 기반 텍스트 요약"""
        # 간단한 문장 분리 및 처음 3문장 추출
        sentences = text.replace("\n", " ").split(".")
        sentences = [s.strip() for s in sentences if s.strip()]
        summary_sentences = sentences[:3]
        summary = ". ".join(summary_sentences) + "." if summary_sentences else text[:200]

        key_points = []
        if len(sentences) > 3:
            key_points = [s.strip() + "." for s in sentences[:5] if len(s.strip()) > 10]

        return {
            "summary": f"[규칙 기반 요약] {summary}",
            "key_points": key_points,
            "source": "rule_based",
        }

    def _chat_rule_based(self, message: str, conversation_id: str) -> Dict[str, Any]:
        """규칙 기반 대화 응답"""
        # 간단한 패턴 매칭
        message_lower = message.lower()

        if any(word in message_lower for word in ["안녕", "hello", "hi"]):
            response = "안녕하세요! BugBloom 금융 AI 어시스턴트입니다. 주식, 시장 분석, 포트폴리오에 대해 질문해 주세요."
        elif any(word in message_lower for word in ["도움", "help"]):
            response = (
                "다음과 같은 도움을 드릴 수 있습니다:\n"
                "- 종목 분석 요청\n"
                "- 시장 동향 질문\n"
                "- 포트폴리오 조언\n"
                "더 상세한 AI 분석을 위해 GEMINI_API_KEY를 설정해 주세요."
            )
        elif any(word in message_lower for word in ["분석", "analyze"]):
            response = "종목 분석을 원하시면 종목 코드와 함께 요청해 주세요. 예: 'AAPL 분석해 줘'"
        else:
            response = (
                "질문을 이해했습니다. 현재 규칙 기반 모드로 동작 중입니다. "
                "더 정확한 AI 분석을 위해 GEMINI_API_KEY 환경 변수를 설정해 주세요."
            )

        return {
            "response": response,
            "conversation_id": conversation_id,
            "source": "rule_based",
        }


# 글로벌 서비스 인스턴스
ai_assistant_service = AIAssistantService()
