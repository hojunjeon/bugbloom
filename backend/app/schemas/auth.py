"""
인증 관련 요청/응답 스키마
"""
from datetime import datetime
from typing import Optional, Any

from pydantic import BaseModel, EmailStr, Field


class UserRegisterRequest(BaseModel):
    """회원가입 요청"""
    email: str = Field(..., description="이메일 주소")
    password: str = Field(..., min_length=8, description="비밀번호 (8자 이상)")
    display_name: Optional[str] = Field(None, description="표시 이름")


class UserLoginRequest(BaseModel):
    """로그인 요청"""
    email: str = Field(..., description="이메일 주소")
    password: str = Field(..., description="비밀번호")


class TokenUserInfo(BaseModel):
    """토큰 응답에 포함되는 사용자 정보"""
    id: str
    email: str
    name: Optional[str] = None


class TokenResponse(BaseModel):
    """토큰 응답"""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int
    user: Optional[TokenUserInfo] = None


class TokenRefreshRequest(BaseModel):
    """토큰 갱신 요청"""
    refresh_token: str


class UserResponse(BaseModel):
    """사용자 정보 응답"""
    id: int
    email: str
    display_name: Optional[str] = None
    is_active: bool = True
    created_at: datetime
    settings: Optional[dict] = None

    class Config:
        from_attributes = True
