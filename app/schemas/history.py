from datetime import datetime
from typing import List

from pydantic import BaseModel, Field

from typing import List, Optional


class PricePoint(BaseModel):
    timestamp: datetime
    price: float = Field(ge=0, le=1)


class MarketHistory(BaseModel):
    token_id: str
    interval: str
    prices: List[PricePoint]

class HistoricalAnalysis(BaseModel):
    token_id: str
    interval: str
    observations: int
    starting_price: float
    current_price: float
    absolute_change: float
    percentage_change: Optional[float] = None
    sma: float
    ema: float
    volatility: float
    window: int