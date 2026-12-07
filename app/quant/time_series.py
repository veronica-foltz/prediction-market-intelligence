from typing import List
import numpy as np


def calculate_absolute_change(prices: List[float]) -> float:
    if len(prices) < 2:
        raise ValueError("At least two prices are required")

    return prices[-1] - prices[0]


def calculate_percentage_change(prices: List[float]) -> float:
    if len(prices) < 2:
        raise ValueError("At least two prices are required")

    if prices[0] == 0:
        raise ValueError("Initial price cannot be zero")

    return ((prices[-1] - prices[0]) / prices[0]) * 100


def calculate_sma(prices: List[float], window: int) -> float:
    if window <= 0 or window > len(prices):
        raise ValueError("Invalid window size")

    return float(np.mean(prices[-window:]))


def calculate_ema(prices: List[float], window: int) -> float:
    if window <= 0 or window > len(prices):
        raise ValueError("Invalid window size")

    multiplier = 2 / (window + 1)
    ema = float(np.mean(prices[:window]))

    for price in prices[window:]:
        ema = (price * multiplier) + (ema * (1 - multiplier))

    return ema


def calculate_volatility(prices: List[float]) -> float:
    if len(prices) < 3:
        raise ValueError("At least three prices are required")

    changes = np.diff(prices)

    return float(np.std(changes, ddof=1))