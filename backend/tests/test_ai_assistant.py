"""
AI 어시스턴트 서비스 테스트
"""
import pytest


class TestAIAssistantService:
    """AI 어시스턴트 서비스 테스트"""

    def test_rule_based_fallback(self):
        """API 키 없을 때 규칙 기반 폴백 확인"""
        from app.services.ai_assistant import AIAssistantService

        service = AIAssistantService()
        # API 키가 설정되지 않은 상태
        assert service.is_gemini_available is False

    def test_rule_based_analysis(self):
        """규칙 기반 분석 응답 확인"""
        from app.services.ai_assistant import AIAssistantService

        service = AIAssistantService()
        result = service._analyze_rule_based("AAPL", "general")

        assert result["symbol"] == "AAPL"
        assert result["source"] == "rule_based"
        assert "AAPL" in result["analysis"]
        assert result["analysis_type"] == "general"

    def test_rule_based_chat_korean(self):
        """규칙 기반 채팅이 한국어로 응답하는지 확인"""
        from app.services.ai_assistant import AIAssistantService

        service = AIAssistantService()
        result = service._chat_rule_based("안녕하세요", "test-conv-id")

        assert result["source"] == "rule_based"
        assert result["conversation_id"] == "test-conv-id"
        # 한국어 응답 확인
        assert "BugBloom" in result["response"] or "어시스턴트" in result["response"]

    def test_rule_based_summarize(self):
        """규칙 기반 요약 확인"""
        from app.services.ai_assistant import AIAssistantService

        service = AIAssistantService()
        text = "Apple reported strong quarterly earnings. Revenue exceeded expectations. Stock price rose."
        result = service._summarize_rule_based(text, None)

        assert result["source"] == "rule_based"
        assert len(result["summary"]) > 0


class TestAIRouter:
    """AI 라우터 테스트"""

    def test_ai_endpoints_exist(self):
        """AI 엔드포인트 존재 확인"""
        from app.routers.ai import router

        route_paths = [route.path for route in router.routes]
        assert "/api/ai/analyze" in route_paths
        assert "/api/ai/summarize" in route_paths
        assert "/api/ai/chat" in route_paths
