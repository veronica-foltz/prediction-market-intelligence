from datetime import datetime
from typing import List

from pydantic import BaseModel, Field


class PricePoint(BaseModel):
    timestamp: datetime
    price: float = Field(ge=0, le=1)


class MarketHistory(BaseModel):
    token_id: str
    interval: str
    prices: List[PricePoint]