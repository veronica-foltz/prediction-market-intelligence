from typing import List, Optional

from pydantic import BaseModel, Field


class MonteCarloRequest(BaseModel):

    current_probability: float = Field(ge=0, le=1)

    drift: float = Field(default=0.0, ge=-1, le=1)

    volatility: float = Field(
        default=0.05,
        ge=0,
        le=1
    )

    periods: int = Field(
        default=30,
        ge=1,
        le=365
    )

    simulations: int = Field(
        default=10000,
        ge=100,
        le=50000
    )

    seed: Optional[int] = Field(default=None, ge=0)


class MonteCarloResult(BaseModel):

    current_probability: float

    simulations: int
    periods: int

    drift: float
    volatility: float

    mean_final_probability: float
    median_final_probability: float
    standard_deviation: float

    percentile_5: float
    percentile_95: float

    probability_of_increase: float
    probability_of_decrease: float

    mean_path: List[float]
    lower_path: List[float]
    upper_path: List[float]


class ValueAtRiskRequest(BaseModel):

    changes: List[float] = Field(
        min_length=2,
        max_length=10000
    )

    confidence: float = Field(
        default=0.95,
        gt=0,
        lt=1
    )


class ValueAtRiskResult(BaseModel):

    confidence_level: float
    observations: int

    value_at_risk: float
    expected_shortfall: float


class DrawdownRequest(BaseModel):

    prices: List[float] = Field(
        min_length=2,
        max_length=10000
    )


class DrawdownResult(BaseModel):

    maximum_drawdown: float
    maximum_drawdown_percentage: float
    maximum_absolute_drawdown: float