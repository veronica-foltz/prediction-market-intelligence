import pytest

from fastapi.testclient import TestClient

from app.main import app

from app.quant.market_analytics import (
    calculate_probability_spread,
    calculate_consensus,
    calculate_entropy,
    calculate_disagreement,
    classify_discrepancy,
    calculate_fair_odds
)


client = TestClient(app)


def test_probability_spread():

    assert calculate_probability_spread(
        0.65, 0.78
    ) == pytest.approx(0.13)


def test_consensus():

    assert calculate_consensus(
        [0.65, 0.78]
    ) == pytest.approx(0.715)


def test_weighted_consensus():

    assert calculate_consensus(
        [0.60, 0.80],
        [1, 3]
    ) == pytest.approx(0.75)


def test_invalid_weights():

    with pytest.raises(ValueError):

        calculate_consensus(
            [0.60, 0.80],
            [1, -1]
        )


def test_zero_weights():

    with pytest.raises(ValueError):

        calculate_consensus(
            [0.60, 0.80],
            [0, 0]
        )


def test_invalid_probability():

    with pytest.raises(ValueError):

        calculate_entropy(1.5)


def test_maximum_entropy():

    assert calculate_entropy(0.5) == pytest.approx(1.0)


def test_zero_entropy():

    assert calculate_entropy(0) == 0
    assert calculate_entropy(1) == 0


def test_disagreement():

    assert calculate_disagreement(
        [0.60, 0.80]
    ) == pytest.approx(0.10)


def test_discrepancy_levels():

    assert classify_discrepancy(0.02) == "low"
    assert classify_discrepancy(0.10) == "moderate"
    assert classify_discrepancy(0.20) == "high"


def test_fair_odds():

    assert calculate_fair_odds(0.5) == 2.0
    assert calculate_fair_odds(0) is None


def test_comparison_endpoint():

    response = client.post(
        "/analytics/compare",
        json={
            "question": "Will inflation fall below 3%?",
            "equivalent_contracts_confirmed": True,
            "probabilities": [
                {
                    "provider": "polymarket",
                    "probability": 0.65
                },
                {
                    "provider": "kalshi",
                    "probability": 0.78
                }
            ]
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["consensus_probability"] == pytest.approx(0.715)
    assert data["spread_percentage_points"] == pytest.approx(13)
    assert data["discrepancy_level"] == "moderate"


def test_unconfirmed_contracts():

    response = client.post(
        "/analytics/compare",
        json={
            "question": "Test market",
            "probabilities": [
                {
                    "provider": "polymarket",
                    "probability": 0.65
                },
                {
                    "provider": "kalshi",
                    "probability": 0.78
                }
            ]
        }
    )

    assert response.status_code == 422


def test_probability_endpoint():

    response = client.post(
        "/analytics/probability",
        json={"probability": 0.70}
    )

    assert response.status_code == 200

    assert response.json()[
        "complementary_probability"
    ] == pytest.approx(0.30)


def test_invalid_probability_endpoint():

    response = client.post(
        "/analytics/probability",
        json={"probability": 1.5}
    )

    assert response.status_code == 422