"""
포트폴리오, 보유 종목, 거래 내역 모델
"""
from datetime import datetime

from sqlalchemy import (
    Column, Integer, String, Float, DateTime, ForeignKey, Boolean, Enum
)
from sqlalchemy.orm import relationship
import enum

from app.database import Base


class TransactionType(str, enum.Enum):
    """거래 유형"""
    BUY = "buy"
    SELL = "sell"


class BrokerType(str, enum.Enum):
    """브로커 유형"""
    MANUAL = "manual"
    ALPACA = "alpaca"
    INTERACTIVE_BROKERS = "interactive_brokers"
    KOREA_INVESTMENT = "korea_investment"


class Portfolio(Base):
    """포트폴리오 테이블"""
    __tablename__ = "portfolios"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    name = Column(String(200), nullable=False)
    description = Column(String(500), nullable=True)
    broker_type = Column(String(50), default=BrokerType.MANUAL.value)
    is_paper = Column(Boolean, default=True)  # 모의 투자가 기본값
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # 관계
    user = relationship("User", back_populates="portfolios")
    holdings = relationship("Holding", back_populates="portfolio", lazy="selectin")
    transactions = relationship("Transaction", back_populates="portfolio", lazy="selectin")


class Holding(Base):
    """보유 종목 테이블"""
    __tablename__ = "holdings"

    id = Column(Integer, primary_key=True, index=True)
    portfolio_id = Column(Integer, ForeignKey("portfolios.id"), nullable=False)
    symbol = Column(String(20), nullable=False)
    quantity = Column(Float, nullable=False, default=0.0)
    avg_cost = Column(Float, nullable=False, default=0.0)
    currency = Column(String(10), default="USD")
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # 관계
    portfolio = relationship("Portfolio", back_populates="holdings")


class Transaction(Base):
    """거래 내역 테이블"""
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)
    portfolio_id = Column(Integer, ForeignKey("portfolios.id"), nullable=False)
    transaction_type = Column(String(10), nullable=False)  # buy / sell
    symbol = Column(String(20), nullable=False)
    quantity = Column(Float, nullable=False)
    price = Column(Float, nullable=False)
    currency = Column(String(10), default="USD")
    fee = Column(Float, default=0.0)
    note = Column(String(500), nullable=True)
    executed_at = Column(DateTime, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)

    # 관계
    portfolio = relationship("Portfolio", back_populates="transactions")
