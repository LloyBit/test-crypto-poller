"""ORM схемы для Postgres."""
from datetime import datetime
from enum import Enum

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    Index,
)
from sqlalchemy.orm import relationship

from app.infrastructure.db.postgres.migration import Base


class PriceTick(Base):
    """Хранит тикер, цену (index price) и UNIX timestamp с биржи Deribit."""

    __tablename__ = "price_ticks"
    __table_args__ = (Index("ix_price_ticks_ticker_timestamp", "ticker", "timestamp"),)

    id = Column(Integer, primary_key=True, autoincrement=True)
    ticker = Column(String(32), nullable=False)
    price = Column(Float, nullable=False)
    timestamp = Column(Integer, nullable=False)

