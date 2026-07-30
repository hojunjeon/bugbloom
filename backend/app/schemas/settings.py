"""
사용자 설정 관련 스키마
"""
from typing import Optional, Dict, Any

from pydantic import BaseModel, Field


class UserSettingsUpdate(BaseModel):
    """사용자 설정 업데이트 요청"""
    display_name: Optional[str] = None
    theme: Optional[str] = Field(None, description="테마: dark, light")
    language: Optional[str] = Field(None, description="언어: ko, en")
    default_currency: Optional[str] = Field(None, description="기본 통화")
    layout_config: Optional[Dict[str, Any]] = None
    api_keys: Optional[Dict[str, str]] = Field(None, description="사용자 API 키 (암호화 저장)")
    notification_settings: Optional[Dict[str, bool]] = None


class UserSettingsResponse(BaseModel):
    """사용자 설정 응답"""
    display_name: Optional[str] = None
    theme: str = "dark"
    language: str = "ko"
    default_currency: str = "USD"
    layout_config: Optional[Dict[str, Any]] = None
    has_api_keys: Dict[str, bool] = {}  # API 키 존재 여부만 반환
    notification_settings: Dict[str, bool] = {}
