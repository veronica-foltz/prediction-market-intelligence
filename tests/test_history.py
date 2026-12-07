import pytest

from unittest.mock import AsyncMock, patch
from fastapi.testclient import TestClient

from app.main import app
from app.services.market_history import normalize_price_history

client = TestClient(app)

SAMPLE_HISTORY = {
    "history": [
        {"t": 1700000000, "p": 0.40},
        {"t": 1700003600, "p": 0.45},
        {"t": 1700007200, "p": 0.50},
        {"t": 1700010800, "p": 0.55},
        {"t": 1700014400, "p": 0.60}
    ]
}


def test_normalize_history():
    history = normalize_price_history(
        "123", "1w", SAMPLE_HISTORY
    )

    assert history.token_id == "123"
    assert len(history.prices) == 5
    assert history.prices[0].price == 0.40


def test_history_sorting():
    raw_data = {
        "history": list(reversed(SAMPLE_HISTORY["history"]))
    }

    history = normalize_price_history("123", "1w", raw_data)

    assert history.prices[0].price == 0.40
    assert history.prices[-1].price == 0.60


def test_invalid_historical_price():
    raw_data = {
        "history": [{"t": 1700000000, "p": 1.5}]
    }

    with pytest.raises(ValueError):
        normalize_price_history("123", "1w", raw_data)


def test_history_endpoint():
    with patch(
        "app.api.markets.get_normalized_history",
        new_callable=AsyncMock
    ) as mock_service:

        mock_service.return_value = normalize_price_history(
            "123", "1w", SAMPLE_HISTORY
        )

        response = client.get("/markets/history/123")

        assert response.status_code == 200
        assert len(response.json()["prices"]) == 5


def test_analysis_endpoint():
    with patch(
        "app.api.markets.get_normalized_history",
        new_callable=AsyncMock
    ) as mock_service:

        mock_service.return_value = normalize_price_history(
            "123", "1w", SAMPLE_HISTORY
        )

        response = client.get("/markets/analysis/123?window=3")

        assert response.status_code == 200

        data = response.json()

        assert data["observations"] == 5
        assert data["absolute_change"] == pytest.approx(0.20)
        assert data["percentage_change"] == pytest.approx(50.0)
        assert data["sma"] == pytest.approx(0.55)
        assert data["ema"] == pytest.approx(0.55)


def test_insufficient_history():
    with patch(
        "app.api.markets.get_normalized_history",
        new_callable=AsyncMock
    ) as mock_service:

        mock_service.return_value = normalize_price_history(
            "123", "1w", {"history": []}
        )

        response = client.get("/markets/analysis/123")

        assert response.status_code == 422