from typing import List, Optional
from pydantic import BaseModel, Field


class MarketOutcome(BaseModel):
    name: str
    price: float = Field(ge=0, le=1)
    implied_probability: float = Field(ge=0, le=1)
    token_id: Optional[str] = None


class Market(BaseModel):
    id: str
    question: str
    outcomes: List[MarketOutcome]
    volume: Optional[float] = Field(default=None, ge=0)
    liquidity: Optional[float] = Field(default=None, ge=0)
    end_date: Optional[str] = None
    active: bool
    closed: bool
    provider: str = "polymarket"
    ticker: Optional[str] = None
    category: Optional[str] = None
    url: Optional[str] = None