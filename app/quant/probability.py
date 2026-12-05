def calculate_implied_probability(
    price: float,
    payout: float = 1.0
) -> float:

    if payout <= 0:
        raise ValueError("Payout must be positive")

    if not 0 <= price <= payout:
        raise ValueError("Price must be between zero and payout")

    return price / payout