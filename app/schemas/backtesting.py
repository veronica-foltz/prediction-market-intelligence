from typing import List, Literal

from pydantic import BaseModel, Field


class EvaluationRequest(BaseModel):

    predictions: List[float] = Field(
        min_length=1,
        max_length=10000
    )

    outcomes: List[Literal[0, 1]] = Field(
        min_length=1,
        max_length=10000
    )

    bins: int = Field(default=10, ge=2, le=100)


class CalibrationBin(BaseModel):

    bin_lower: float
    bin_upper: float
    observations: int
    mean_prediction: float
    observed_frequency: float
    calibration_error: float


class CalibrationResult(BaseModel):

    bins: List[CalibrationBin]
    expected_calibration_error: float


class EvaluationResult(BaseModel):

    observations: int

    brier_score: float
    baseline_brier_score: float
    brier_skill_score: float

    log_loss: float
    accuracy: float

    calibration: CalibrationResult


class BacktestRequest(BaseModel):

    prices: List[float] = Field(
        min_length=4,
        max_length=5000
    )

    model: Literal[
        "linear",
        "exponential",
        "naive"
    ] = "linear"

    training_window: int = Field(
        default=5,
        ge=3,
        le=1000
    )

    alpha: float = Field(
        default=0.3,
        gt=0,
        le=1
    )


class BacktestResult(BaseModel):

    model: str
    training_window: int

    observations: int
    test_observations: int

    indices: List[int]
    predictions: List[float]
    actual: List[float]
    baseline_predictions: List[float]

    mae: float
    rmse: float
    baseline_rmse: float

    outperforms_baseline: bool