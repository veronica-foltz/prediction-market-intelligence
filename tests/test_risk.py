import pytest

from fastapi.testclient import TestClient

from app.main import app

from app.quant.risk import (
    monte_carlo_simulation,
    calculate_value_at_risk,
    calculate_maximum_drawdown
)


client = TestClient(app)


def test_monte_carlo():

    result = monte_carlo_simulation(
        0.60,
        simulations=1000,
        seed=42
    )

    assert result["simulations"] == 1000

    assert 0 <= result["mean_final_probability"] <= 1


def test_simulation_reproducibility():

    first = monte_carlo_simulation(
        0.60,
        simulations=1000,
        seed=42
    )

    second = monte_carlo_simulation(
        0.60,
        simulations=1000,
        seed=42
    )

    assert first == second


def test_zero_volatility():

    result = monte_carlo_simulation(
        0.60,
        volatility=0,
        simulations=1000,
        seed=42
    )

    assert result["mean_final_probability"] == pytest.approx(0.60)


def test_simulation_bounds():

    result = monte_carlo_simulation(
        0.90,
        volatility=0.50,
        simulations=1000,
        seed=42
    )

    assert all(
        0 <= value <= 1
        for value in result["mean_path"]
    )


def test_simulation_path_length():

    result = monte_carlo_simulation(
        0.60,
        periods=10,
        simulations=1000
    )

    assert len(result["mean_path"]) == 11


def test_invalid_volatility():

    with pytest.raises(ValueError):

        monte_carlo_simulation(
            0.60,
            volatility=-0.1
        )


def test_invalid_probability():

    with pytest.raises(ValueError):

        monte_carlo_simulation(1.5)


def test_simulation_size_limit():

    with pytest.raises(ValueError):

        monte_carlo_simulation(
            0.60,
            periods=365,
            simulations=50000
        )


def test_value_at_risk():

    result = calculate_value_at_risk(
        [-0.10, -0.05, 0.02, 0.04, 0.08]
    )

    assert result["value_at_risk"] == pytest.approx(0.09)


def test_expected_shortfall():

    result = calculate_value_at_risk(
        [-0.10, -0.05, 0.02, 0.04, 0.08]
    )

    assert result["expected_shortfall"] == pytest.approx(0.10)


def test_invalid_confidence():

    with pytest.raises(ValueError):

        calculate_value_at_risk(
            [-0.10, 0.05],
            confidence=1.5
        )


def test_maximum_drawdown():

    result = calculate_maximum_drawdown(
        [0.50, 0.80, 0.40, 0.60]
    )

    assert result["maximum_drawdown"] == pytest.approx(0.50)


def test_absolute_drawdown():

    result = calculate_maximum_drawdown(
        [0.50, 0.80, 0.40, 0.60]
    )

    assert result["maximum_absolute_drawdown"] == pytest.approx(0.40)


def test_no_drawdown():

    result = calculate_maximum_drawdown(
        [0.40, 0.50, 0.60]
    )

    assert result["maximum_drawdown"] == 0


def test_monte_carlo_endpoint():

    response = client.post(
        "/risk/monte-carlo",
        json={
            "current_probability": 0.60,
            "simulations": 1000,
            "periods": 10,
            "seed": 42
        }
    )

    assert response.status_code == 200


def test_var_endpoint():

    response = client.post(
        "/risk/value-at-risk",
        json={
            "changes": [-0.10, -0.05, 0.02, 0.04, 0.08]
        }
    )

    assert response.status_code == 200


def test_drawdown_endpoint():

    response = client.post(
        "/risk/drawdown",
        json={
            "prices": [0.50, 0.80, 0.40, 0.60]
        }
    )

    assert response.status_code == 200

    assert response.json()[
        "maximum_drawdown_percentage"
    ] == pytest.approx(50)