"""
사용자 레이아웃 설정 모델
"""
from datetime import datetime

from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship

from app.database import Base


class UserLayout(Base):
    """사용자 레이아웃 설정 테이블 (JSON으로 대시보드 구성 저장)"""
    __tablename__ = "user_layouts"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    name = Column(String(100), nullable=False, default="default")
    layout_config = Column(JSON, nullable=False, default=dict)
    is_active = Column(Integer, default=1)  # 현재 활성 레이아웃 여부
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # 관계
    user = relationship("User", back_populates="layouts")
