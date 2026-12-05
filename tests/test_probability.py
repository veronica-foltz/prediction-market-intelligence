import pytest

from app.quant.probability import calculate_implied_probability


def test_implied_probability():
    assert calculate_implied_probability(0.65) == 0.65


def test_zero_probability():
    assert calculate_implied_probability(0.0) == 0.0


def test_certain_probability():
    assert calculate_implied_probability(1.0) == 1.0


def test_custom_payout():
    assert calculate_implied_probability(5.0, 10.0) == 0.5


def test_negative_price():
    with pytest.raises(ValueError):
        calculate_implied_probability(-0.25)


def test_price_exceeds_payout():
    with pytest.raises(ValueError):
        calculate_implied_probability(1.25)


def test_invalid_payout():
    with pytest.raises(ValueError):
        calculate_implied_probability(0.5, 0)