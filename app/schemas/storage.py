from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict


class StoredMarket(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: int
    external_id: str
    provider: str
    question: str

    ticker: Optional[str] = None
    category: Optional[str] = None

    volume: Optional[float] = None
    liquidity: Optional[float] = None

    active: bool
    closed: bool

    end_date: Optional[str] = None

    created_at: datetime
    updated_at: datetime


class StoredSnapshot(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: int
    market_id: int

    outcome: str
    token_id: Optional[str] = None

    price: float
    implied_probability: float

    volume: Optional[float] = None
    liquidity: Optional[float] = None

    captured_at: datetime


class CollectionResult(BaseModel):

    provider: str
    markets_processed: int
    snapshots_created: int