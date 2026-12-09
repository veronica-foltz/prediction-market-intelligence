from typing import List

from pydantic import BaseModel, Field


class BayesianRequest(BaseModel):

    prior_alpha: float = Field(default=1.0, gt=0)
    prior_beta: float = Field(default=1.0, gt=0)

    successes: int = Field(ge=0)
    failures: int = Field(ge=0)

    confidence: float = Field(
        default=0.95,
        gt=0,
        lt=1
    )


class BayesianResult(BaseModel):

    prior_probability: float
    posterior_probability: float

    posterior_alpha: float
    posterior_beta: float

    credible_interval_lower: float
    credible_interval_upper: float

    confidence_level: float
    observations: int


class LinearForecastRequest(BaseModel):

    prices: List[float] = Field(
        min_length=3,
        max_length=10000
    )

    periods: int = Field(
        default=5,
        ge=1,
        le=100
    )


class LinearForecastResult(BaseModel):

    model: str
    observations: int
    current_probability: float

    forecast: List[float]

    slope: float
    intercept: float
    r_squared: float
    training_rmse: float
    trend: str


class ExponentialForecastRequest(BaseModel):

    prices: List[float] = Field(
        min_length=2,
        max_length=10000
    )

    alpha: float = Field(
        default=0.3,
        gt=0,
        le=1
    )

    periods: int = Field(
        default=5,
        ge=1,
        le=100
    )


class ExponentialForecastResult(BaseModel):

    model: str
    observations: int
    current_probability: float
    smoothed_probability: float

    alpha: float
    forecast: List[float]
    one_step_rmse: float