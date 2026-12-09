import pytest

from fastapi.testclient import TestClient

from app.main import app

from app.quant.forecasting import (
    bayesian_probability,
    linear_probability_forecast,
    exponential_probability_forecast
)


client = TestClient(app)

PRICES = [0.40, 0.45, 0.50, 0.55, 0.60]


def test_bayesian_probability():

    result = bayesian_probability(1, 1, 7, 3)

    assert result["posterior_probability"] == pytest.approx(8 / 12)


def test_bayesian_prior():

    result = bayesian_probability(2, 2, 0, 0)

    assert result["posterior_probability"] == 0.5


def test_bayesian_credible_interval():

    result = bayesian_probability(1, 1, 7, 3)

    assert (
        result["credible_interval_lower"]
        < result["posterior_probability"]
        < result["credible_interval_upper"]
    )


def test_invalid_bayesian_prior():

    with pytest.raises(ValueError):
        bayesian_probability(0, 1, 7, 3)


def test_linear_forecast():

    result = linear_probability_forecast(PRICES, 3)

    assert result["forecast"] == pytest.approx(
        [0.65, 0.70, 0.75]
    )


def test_linear_trend():

    result = linear_probability_forecast(PRICES)

    assert result["trend"] == "increasing"


def test_linear_r_squared():

    result = linear_probability_forecast(PRICES)

    assert result["r_squared"] == pytest.approx(1.0)


def test_forecast_probability_bounds():

    result = linear_probability_forecast(
        [0.70, 0.80, 0.90],
        10
    )

    assert all(
        0 <= value <= 1
        for value in result["forecast"]
    )


def test_insufficient_linear_data():

    with pytest.raises(ValueError):
        linear_probability_forecast([0.5])


def test_exponential_forecast():

    result = exponential_probability_forecast(
        [0.40, 0.60],
        alpha=0.5,
        periods=3
    )

    assert result["forecast"] == pytest.approx(
        [0.50, 0.50, 0.50]
    )


def test_exponential_alpha_one():

    result = exponential_probability_forecast(
        PRICES,
        alpha=1.0
    )

    assert result["smoothed_probability"] == 0.60


def test_invalid_alpha():

    with pytest.raises(ValueError):
        exponential_probability_forecast(PRICES, alpha=0)


def test_invalid_forecast_probability():

    with pytest.raises(ValueError):
        linear_probability_forecast([0.4, 0.5, 1.5])


def test_bayesian_endpoint():

    response = client.post(
        "/forecasting/bayesian",
        json={
            "prior_alpha": 1,
            "prior_beta": 1,
            "successes": 7,
            "failures": 3
        }
    )

    assert response.status_code == 200

    assert response.json()[
        "posterior_probability"
    ] == pytest.approx(8 / 12)


def test_linear_endpoint():

    response = client.post(
        "/forecasting/linear",
        json={
            "prices": PRICES,
            "periods": 3
        }
    )

    assert response.status_code == 200
    assert len(response.json()["forecast"]) == 3


def test_exponential_endpoint():

    response = client.post(
        "/forecasting/exponential",
        json={
            "prices": PRICES,
            "alpha": 0.3,
            "periods": 5
        }
    )

    assert response.status_code == 200
    assert len(response.json()["forecast"]) == 5


def test_invalid_forecast_endpoint():

    response = client.post(
        "/forecasting/linear",
        json={
            "prices": [0.5, 0.6, 1.5],
            "periods": 3
        }
    )

    assert response.status_code == 422