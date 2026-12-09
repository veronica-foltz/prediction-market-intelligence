import math

from typing import List, Optional


def validate_probability(probability: float):

    if not math.isfinite(probability) or not 0 <= probability <= 1:
        raise ValueError("Probability must be between 0 and 1")


def calculate_probability_spread(
    probability_a: float,
    probability_b: float
) -> float:

    validate_probability(probability_a)
    validate_probability(probability_b)

    return abs(probability_a - probability_b)


def calculate_consensus(
    probabilities: List[float],
    weights: Optional[List[float]] = None
) -> float:

    if not probabilities:
        raise ValueError("At least one probability is required")

    for probability in probabilities:
        validate_probability(probability)

    if weights is None:
        return sum(probabilities) / len(probabilities)

    if len(weights) != len(probabilities):
        raise ValueError("Weights must match probabilities")

    if any(not math.isfinite(w) or w < 0 for w in weights):
        raise ValueError("Invalid weights")

    total_weight = sum(weights)

    if total_weight <= 0:
        raise ValueError("Total weight must be positive")

    return sum(
        p * w for p, w in zip(probabilities, weights)
    ) / total_weight


def calculate_entropy(probability: float) -> float:

    validate_probability(probability)

    if probability in (0, 1):
        return 0.0

    return -(
        probability * math.log2(probability)
        + (1 - probability) * math.log2(1 - probability)
    )


def calculate_disagreement(
    probabilities: List[float]
) -> float:

    if len(probabilities) < 2:
        raise ValueError("At least two probabilities are required")

    consensus = calculate_consensus(probabilities)

    variance = sum(
        (p - consensus) ** 2
        for p in probabilities
    ) / len(probabilities)

    return math.sqrt(variance)


def classify_discrepancy(spread: float) -> str:

    validate_probability(spread)

    if spread >= 0.15:
        return "high"

    if spread >= 0.05:
        return "moderate"

    return "low"


def calculate_fair_odds(probability: float) -> Optional[float]:

    validate_probability(probability)

    if probability == 0:
        return None

    return 1 / probability