import pytest

from fastapi.testclient import TestClient

from app.main import app

from app.quant.backtesting import (
    calculate_brier_score,
    calculate_log_loss,
    calculate_accuracy,
    calculate_calibration,
    evaluate_predictions,
    walk_forward_backtest
)


client = TestClient(app)

PRICES = [
    0.30, 0.35, 0.40, 0.45, 0.50,
    0.55, 0.60, 0.65, 0.70, 0.75
]


def test_perfect_brier_score():

    assert calculate_brier_score(
        [1, 0, 1],
        [1, 0, 1]
    ) == 0


def test_worst_brier_score():

    assert calculate_brier_score(
        [0, 1],
        [1, 0]
    ) == 1


def test_baseline_brier_score():

    assert calculate_brier_score(
        [0.5, 0.5],
        [1, 0]
    ) == 0.25


def test_brier_score():

    assert calculate_brier_score(
        [0.8, 0.2],
        [1, 0]
    ) == pytest.approx(0.04)


def test_log_loss():

    assert calculate_log_loss(
        [0.5, 0.5],
        [1, 0]
    ) == pytest.approx(0.693147)


def test_perfect_log_loss():

    assert calculate_log_loss(
        [1, 0],
        [1, 0]
    ) < 1e-10


def test_accuracy():

    assert calculate_accuracy(
        [0.8, 0.2, 0.7],
        [1, 0, 1]
    ) == 1


def test_mismatched_observations():

    with pytest.raises(ValueError):

        calculate_brier_score(
            [0.5, 0.6],
            [1]
        )


def test_invalid_outcomes():

    with pytest.raises(ValueError):

        calculate_brier_score(
            [0.5, 0.6],
            [1, 2]
        )


def test_invalid_probability():

    with pytest.raises(ValueError):

        calculate_brier_score(
            [1.5],
            [1]
        )


def test_calibration():

    result = calculate_calibration(
        [0.5, 0.5, 0.5, 0.5],
        [1, 0, 1, 0]
    )

    assert result["expected_calibration_error"] == 0


def test_calibration_boundary():

    result = calculate_calibration(
        [0, 1],
        [0, 1]
    )

    assert result["expected_calibration_error"] == 0


def test_brier_skill_score():

    result = evaluate_predictions(
        [0.8, 0.2],
        [1, 0]
    )

    assert result["brier_skill_score"] == pytest.approx(0.84)


def test_linear_backtest():

    result = walk_forward_backtest(
        PRICES,
        model="linear",
        training_window=5
    )

    assert result["test_observations"] == 5
    assert result["rmse"] == pytest.approx(0)
    assert result["outperforms_baseline"] is True


def test_exponential_backtest():

    result = walk_forward_backtest(
        PRICES,
        model="exponential",
        training_window=5
    )

    assert len(result["predictions"]) == 5


def test_naive_backtest():

    result = walk_forward_backtest(
        PRICES,
        model="naive",
        training_window=5
    )

    assert result["rmse"] == pytest.approx(
        result["baseline_rmse"]
    )

    assert result["outperforms_baseline"] is False


def test_no_future_data_leakage():

    first = walk_forward_backtest(
        PRICES,
        training_window=5
    )

    changed_prices = PRICES.copy()
    changed_prices[5] = 0.99

    second = walk_forward_backtest(
        changed_prices,
        training_window=5
    )

    assert first["predictions"][0] == pytest.approx(
        second["predictions"][0]
    )


def test_insufficient_backtest_data():

    with pytest.raises(ValueError):

        walk_forward_backtest(
            [0.4, 0.5, 0.6],
            training_window=5
        )


def test_evaluation_endpoint():

    response = client.post(
        "/backtesting/evaluate",
        json={
            "predictions": [0.8, 0.2],
            "outcomes": [1, 0]
        }
    )

    assert response.status_code == 200

    assert response.json()["brier_score"] == pytest.approx(0.04)


def test_backtest_endpoint():

    response = client.post(
        "/backtesting/walk-forward",
        json={
            "prices": PRICES,
            "model": "linear",
            "training_window": 5
        }
    )

    assert response.status_code == 200


def test_invalid_evaluation_endpoint():

    response = client.post(
        "/backtesting/evaluate",
        json={
            "predictions": [0.8, 0.2],
            "outcomes": [1]
        }
    )

    assert response.status_code == 422