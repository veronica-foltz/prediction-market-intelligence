import numpy as np

from typing import List
from scipy.stats import beta, linregress

from app.quant.market_analytics import validate_probability


def bayesian_probability(
    prior_alpha: float,
    prior_beta: float,
    successes: int,
    failures: int,
    confidence: float = 0.95
) -> dict:

    if prior_alpha <= 0 or prior_beta <= 0:
        raise ValueError("Prior parameters must be positive")

    if successes < 0 or failures < 0:
        raise ValueError("Observations cannot be negative")

    if not 0 < confidence < 1:
        raise ValueError("Invalid confidence level")

    posterior_alpha = prior_alpha + successes
    posterior_beta = prior_beta + failures

    prior_mean = prior_alpha / (prior_alpha + prior_beta)

    posterior_mean = posterior_alpha / (
        posterior_alpha + posterior_beta
    )

    lower, upper = beta.interval(
        confidence,
        posterior_alpha,
        posterior_beta
    )

    return {
        "prior_probability": prior_mean,
        "posterior_probability": posterior_mean,
        "posterior_alpha": posterior_alpha,
        "posterior_beta": posterior_beta,
        "credible_interval_lower": float(lower),
        "credible_interval_upper": float(upper),
        "confidence_level": confidence,
        "observations": successes + failures
    }


def linear_probability_forecast(
    prices: List[float],
    periods: int = 5
) -> dict:

    if len(prices) < 3:
        raise ValueError("At least three observations required")

    if periods < 1:
        raise ValueError("Forecast periods must be positive")

    for price in prices:
        validate_probability(price)

    x = np.arange(len(prices))
    y = np.array(prices)

    model = linregress(x, y)

    predictions = []

    for period in range(1, periods + 1):

        index = len(prices) - 1 + period

        prediction = model.intercept + model.slope * index

        predictions.append(
            float(np.clip(prediction, 0, 1))
        )

    fitted = model.intercept + model.slope * x

    rmse = float(
        np.sqrt(np.mean((y - fitted) ** 2))
    )

    if model.slope > 1e-12:
        trend = "increasing"
    elif model.slope < -1e-12:
        trend = "decreasing"
    else:
        trend = "stable"

    return {
        "model": "linear_regression",
        "observations": len(prices),
        "current_probability": prices[-1],
        "forecast": predictions,
        "slope": float(model.slope),
        "intercept": float(model.intercept),
        "r_squared": float(model.rvalue ** 2),
        "training_rmse": rmse,
        "trend": trend
    }


def exponential_probability_forecast(
    prices: List[float],
    alpha: float = 0.3,
    periods: int = 5
) -> dict:

    if len(prices) < 2:
        raise ValueError("At least two observations required")

    if not 0 < alpha <= 1:
        raise ValueError("Alpha must be between 0 and 1")

    if periods < 1:
        raise ValueError("Forecast periods must be positive")

    for price in prices:
        validate_probability(price)

    smoothed = prices[0]
    errors = []

    for price in prices[1:]:

        errors.append((price - smoothed) ** 2)

        smoothed = (
            alpha * price
            + (1 - alpha) * smoothed
        )

    rmse = float(np.sqrt(np.mean(errors)))

    return {
        "model": "exponential_smoothing",
        "observations": len(prices),
        "current_probability": prices[-1],
        "smoothed_probability": float(smoothed),
        "alpha": alpha,
        "forecast": [float(smoothed)] * periods,
        "one_step_rmse": rmse
    }