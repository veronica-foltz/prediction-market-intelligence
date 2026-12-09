from typing import List, Optional

from pydantic import BaseModel, Field


class ProviderProbability(BaseModel):

    provider: str
    probability: float = Field(ge=0, le=1)
    weight: float = Field(default=1.0, ge=0)


class MarketComparisonRequest(BaseModel):

    question: str

    probabilities: List[ProviderProbability] = Field(
        min_length=2
    )

    equivalent_contracts_confirmed: bool = False


class MarketComparisonResult(BaseModel):

    question: str
    probabilities: List[ProviderProbability]

    consensus_probability: float
    weighted_consensus: float

    minimum_probability: float
    maximum_probability: float

    probability_spread: float
    spread_percentage_points: float

    disagreement: float
    entropy: float

    discrepancy_level: str

    highest_probability_provider: str
    lowest_probability_provider: str


class ProbabilityAnalysisRequest(BaseModel):

    probability: float = Field(ge=0, le=1)


class ProbabilityAnalysisResult(BaseModel):

    probability: float
    complementary_probability: float

    entropy: float

    fair_decimal_odds: Optional[float]
    complementary_decimal_odds: Optional[float]