import math
import numpy as np

from typing import List, Optional

from app.quant.market_analytics import validate_probability


def monte_carlo_simulation(
    current_probability: float,
    drift: float = 0.0,
    volatility: float = 0.05,
    periods: int = 30,
    simulations: int = 10000,
    seed: Optional[int] = None
) -> dict:

    validate_probability(current_probability)

    if not math.isfinite(drift):
        raise ValueError("Invalid drift")

    if not math.isfinite(volatility) or volatility < 0:
        raise ValueError("Invalid volatility")

    if periods < 1 or simulations < 1:
        raise ValueError("Invalid simulation parameters")

    if periods * simulations > 5000000:
        raise ValueError("Simulation size exceeds limit")

    rng = np.random.default_rng(seed)

    paths = np.zeros((simulations, periods + 1))

    paths[:, 0] = current_probability

    for period in range(1, periods + 1):

        shocks = rng.normal(
            loc=drift,
            scale=volatility,
            size=simulations
        )

        paths[:, period] = np.clip(
            paths[:, period - 1] + shocks,
            0,
            1
        )

    final_probabilities = paths[:, -1]

    return {
        "current_probability": current_probability,
        "simulations": simulations,
        "periods": periods,
        "drift": drift,
        "volatility": volatility,

        "mean_final_probability": float(
            np.mean(final_probabilities)
        ),

        "median_final_probability": float(
            np.median(final_probabilities)
        ),

        "standard_deviation": float(
            np.std(final_probabilities)
        ),

        "percentile_5": float(
            np.percentile(final_probabilities, 5)
        ),

        "percentile_95": float(
            np.percentile(final_probabilities, 95)
        ),

        "probability_of_increase": float(
            np.mean(final_probabilities > current_probability)
        ),

        "probability_of_decrease": float(
            np.mean(final_probabilities < current_probability)
        ),

        "mean_path": np.mean(
            paths, axis=0
        ).tolist(),

        "lower_path": np.percentile(
            paths, 5, axis=0
        ).tolist(),

        "upper_path": np.percentile(
            paths, 95, axis=0
        ).tolist()
    }


def calculate_value_at_risk(
    changes: List[float],
    confidence: float = 0.95
) -> dict:

    if len(changes) < 2:
        raise ValueError("At least two observations required")

    if not 0 < confidence < 1:
        raise ValueError("Invalid confidence level")

    if any(not math.isfinite(change) for change in changes):
        raise ValueError("Invalid observations")

    losses = -np.array(changes, dtype=float)

    var = float(
        np.quantile(losses, confidence)
    )

    tail_losses = losses[losses >= var]

    expected_shortfall = float(
        np.mean(tail_losses)
    )

    return {
        "confidence_level": confidence,
        "observations": len(changes),
        "value_at_risk": var,
        "expected_shortfall": expected_shortfall
    }


def calculate_maximum_drawdown(
    prices: List[float]
) -> dict:

    if len(prices) < 2:
        raise ValueError("At least two observations required")

    for price in prices:
        validate_probability(price)

    peak = prices[0]

    maximum_drawdown = 0.0
    maximum_absolute_drawdown = 0.0

    for price in prices:

        peak = max(peak, price)

        absolute_drawdown = peak - price

        maximum_absolute_drawdown = max(
            maximum_absolute_drawdown,
            absolute_drawdown
        )

        if peak > 0:

            drawdown = absolute_drawdown / peak

            maximum_drawdown = max(
                maximum_drawdown,
                drawdown
            )

    return {
        "maximum_drawdown": maximum_drawdown,
        "maximum_drawdown_percentage": maximum_drawdown * 100,
        "maximum_absolute_drawdown": maximum_absolute_drawdown
    }