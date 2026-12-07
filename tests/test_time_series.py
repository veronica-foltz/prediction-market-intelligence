import pytest

from app.quant.time_series import (
    calculate_absolute_change,
    calculate_percentage_change,
    calculate_sma,
    calculate_ema,
    calculate_volatility
)

PRICES = [0.40, 0.45, 0.50, 0.55, 0.60]


def test_absolute_change():
    assert calculate_absolute_change(PRICES) == pytest.approx(0.20)


def test_percentage_change():
    assert calculate_percentage_change(PRICES) == pytest.approx(50.0)


def test_sma():
    assert calculate_sma(PRICES, 3) == pytest.approx(0.55)


def test_ema():
    assert calculate_ema(PRICES, 3) == pytest.approx(0.55)


def test_constant_change_volatility():
    assert calculate_volatility(PRICES) == pytest.approx(0.0)


def test_nonzero_volatility():
    prices = [0.40, 0.50, 0.40]
    assert calculate_volatility(prices) == pytest.approx(0.141421356)


def test_invalid_sma_window():
    with pytest.raises(ValueError):
        calculate_sma(PRICES, 10)


def test_invalid_ema_window():
    with pytest.raises(ValueError):
        calculate_ema(PRICES, 0)


def test_zero_initial_price():
    with pytest.raises(ValueError):
        calculate_percentage_change([0.0, 0.50])


def test_insufficient_prices():
    with pytest.raises(ValueError):
        calculate_absolute_change([0.50])


def test_insufficient_volatility_data():
    with pytest.raises(ValueError):
        calculate_volatility([0.40, 0.50])