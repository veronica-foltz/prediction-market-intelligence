import math
import numpy as np

from typing import List

from app.quant.market_analytics import validate_probability

from app.quant.forecasting import (
    linear_probability_forecast,
    exponential_probability_forecast
)


def validate_predictions(
    predictions: List[float],
    outcomes: List[int]
):

    if not predictions:
        raise ValueError("Predictions cannot be empty")

    if len(predictions) != len(outcomes):
        raise ValueError("Predictions and outcomes must match")

    for prediction in predictions:
        validate_probability(prediction)

    if any(outcome not in (0, 1) for outcome in outcomes):
        raise ValueError("Outcomes must be binary")


def calculate_brier_score(
    predictions: List[float],
    outcomes: List[int]
) -> float:

    validate_predictions(predictions, outcomes)

    return float(np.mean(
        (np.array(predictions) - np.array(outcomes)) ** 2
    ))


def calculate_log_loss(
    predictions: List[float],
    outcomes: List[int]
) -> float:

    validate_predictions(predictions, outcomes)

    probabilities = np.clip(
        predictions,
        1e-15,
        1 - 1e-15
    )

    actual = np.array(outcomes)

    return float(-np.mean(
        actual * np.log(probabilities)
        + (1 - actual) * np.log(1 - probabilities)
    ))


def calculate_accuracy(
    predictions: List[float],
    outcomes: List[int]
) -> float:

    validate_predictions(predictions, outcomes)

    classified = [
        int(probability >= 0.5)
        for probability in predictions
    ]

    return float(np.mean(
        np.array(classified) == np.array(outcomes)
    ))


def calculate_calibration(
    predictions: List[float],
    outcomes: List[int],
    bins: int = 10
) -> dict:

    validate_predictions(predictions, outcomes)

    if bins < 2 or bins > 100:
        raise ValueError("Invalid number of bins")

    groups = [[] for _ in range(bins)]

    for probability, outcome in zip(predictions, outcomes):

        index = min(int(probability * bins), bins - 1)

        groups[index].append((probability, outcome))

    results = []
    calibration_error = 0.0

    for index, group in enumerate(groups):

        if not group:
            continue

        mean_prediction = sum(
            item[0] for item in group
        ) / len(group)

        observed_frequency = sum(
            item[1] for item in group
        ) / len(group)

        error = abs(mean_prediction - observed_frequency)

        calibration_error += (
            len(group) / len(predictions)
        ) * error

        results.append({
            "bin_lower": index / bins,
            "bin_upper": (index + 1) / bins,
            "observations": len(group),
            "mean_prediction": mean_prediction,
            "observed_frequency": observed_frequency,
            "calibration_error": error
        })

    return {
        "bins": results,
        "expected_calibration_error": calibration_error
    }


def evaluate_predictions(
    predictions: List[float],
    outcomes: List[int],
    bins: int = 10
) -> dict:

    validate_predictions(predictions, outcomes)

    brier = calculate_brier_score(
        predictions, outcomes
    )

    baseline = calculate_brier_score(
        [0.5] * len(outcomes),
        outcomes
    )

    return {
        "observations": len(predictions),
        "brier_score": brier,
        "baseline_brier_score": baseline,
        "brier_skill_score": 1 - brier / baseline,
        "log_loss": calculate_log_loss(
            predictions, outcomes
        ),
        "accuracy": calculate_accuracy(
            predictions, outcomes
        ),
        "calibration": calculate_calibration(
            predictions, outcomes, bins
        )
    }


def walk_forward_backtest(
    prices: List[float],
    model: str = "linear",
    training_window: int = 5,
    alpha: float = 0.3
) -> dict:

    if model not in ("linear", "exponential", "naive"):
        raise ValueError("Unsupported forecasting model")

    if training_window < 3:
        raise ValueError("Training window must be at least 3")

    if len(prices) <= training_window:
        raise ValueError("Insufficient historical observations")

    if not 0 < alpha <= 1:
        raise ValueError("Invalid alpha")

    for price in prices:
        validate_probability(price)

    predictions = []
    actual = []
    baseline_predictions = []
    indices = []

    for index in range(training_window, len(prices)):

        training_data = prices[
            index - training_window:index
        ]

        if model == "linear":

            forecast = linear_probability_forecast(
                training_data,
                periods=1
            )["forecast"][0]

        elif model == "exponential":

            forecast = exponential_probability_forecast(
                training_data,
                alpha=alpha,
                periods=1
            )["forecast"][0]

        else:

            forecast = training_data[-1]

        predictions.append(forecast)
        actual.append(prices[index])
        baseline_predictions.append(prices[index - 1])
        indices.append(index)

    errors = np.array(predictions) - np.array(actual)

    baseline_errors = (
        np.array(baseline_predictions) - np.array(actual)
    )

    mae = float(np.mean(np.abs(errors)))
    rmse = float(np.sqrt(np.mean(errors ** 2)))

    baseline_rmse = float(
        np.sqrt(np.mean(baseline_errors ** 2))
    )

    return {
        "model": model,
        "training_window": training_window,
        "observations": len(prices),
        "test_observations": len(actual),
        "indices": indices,
        "predictions": predictions,
        "actual": actual,
        "baseline_predictions": baseline_predictions,
        "mae": mae,
        "rmse": rmse,
        "baseline_rmse": baseline_rmse,
        "outperforms_baseline": rmse < baseline_rmse
    }