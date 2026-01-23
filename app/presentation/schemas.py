from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, field_validator


class PriceTickResponse(BaseModel):
    """Ответ: тикер, цена, UNIX timestamp."""

    ticker: str
    price: float
    timestamp: int

