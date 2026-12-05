import pytest
import httpx

from unittest.mock import AsyncMock, patch
from fastapi.testclient import TestClient

from app.main import app
from app.services.polymarket import normalize_market

client = TestClient(app)

SAMPLE_MARKET = {
    "id": "123",
    "question": "Will inflation fall below 3%?",
    "outcomes": '["Yes", "No"]',
    "outcomePrices": '["0.65", "0.35"]',
    "volume": "100000",
    "liquidity": "25000",
    "endDate": "2027-12-31",
    "active": True,
    "closed": False
}


def test_normalize_market():
    market = normalize_market(SAMPLE_MARKET)

    assert market.id == "123"
    assert market.volume == 100000
    assert market.liquidity == 25000
    assert len(market.outcomes) == 2


def test_normalized_probabilities():
    market = normalize_market(SAMPLE_MARKET)

    assert market.outcomes[0].implied_probability == 0.65
    assert market.outcomes[1].implied_probability == 0.35


def test_mismatched_outcomes():
    invalid_market = {
        **SAMPLE_MARKET,
        "outcomePrices": '["0.65"]'
    }

    with pytest.raises(ValueError):
        normalize_market(invalid_market)


def test_active_markets_endpoint():
    with patch(
        "app.api.markets.get_normalized_markets",
        new_callable=AsyncMock
    ) as mock_service:

        mock_service.return_value = [
            normalize_market(SAMPLE_MARKET)
        ]

        response = client.get("/markets/active?limit=1")

        assert response.status_code == 200
        assert len(response.json()) == 1
        mock_service.assert_awaited_once_with(1)


def test_invalid_market_limit():
    response = client.get("/markets/active?limit=0")
    assert response.status_code == 422


def test_market_provider_timeout():
    with patch(
        "app.api.markets.get_normalized_markets",
        new_callable=AsyncMock
    ) as mock_service:

        mock_service.side_effect = httpx.TimeoutException(
            "Request timed out"
        )

        response = client.get("/markets/active")

        assert response.status_code == 504