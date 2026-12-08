import pytest

from unittest.mock import AsyncMock, patch
from fastapi.testclient import TestClient

from app.main import app

from app.services.providers.registry import (
    get_provider,
    list_providers
)

from app.services.providers.kalshi import normalize_kalshi_market


client = TestClient(app)


SAMPLE_KALSHI_MARKET = {
    "ticker": "TEST-MARKET",
    "title": "Will inflation fall below 3%?",
    "market_type": "binary",
    "last_price_dollars": "0.65",
    "volume_fp": "10000.00",
    "close_time": "2027-12-31T00:00:00Z",
    "status": "active"
}


def test_provider_registry():
    assert "polymarket" in list_providers()
    assert "kalshi" in list_providers()


def test_get_polymarket_provider():
    assert get_provider("polymarket").name == "polymarket"


def test_get_kalshi_provider():
    assert get_provider("kalshi").name == "kalshi"


def test_invalid_provider():
    with pytest.raises(ValueError):
        get_provider("unknown")


def test_normalize_kalshi_market():

    market = normalize_kalshi_market(SAMPLE_KALSHI_MARKET)

    assert market.provider == "kalshi"
    assert market.ticker == "TEST-MARKET"
    assert market.active is True
    assert market.volume == 10000


def test_kalshi_probabilities():

    market = normalize_kalshi_market(SAMPLE_KALSHI_MARKET)

    assert market.outcomes[0].price == pytest.approx(0.65)
    assert market.outcomes[1].price == pytest.approx(0.35)


def test_list_providers_endpoint():

    response = client.get("/providers/")

    assert response.status_code == 200
    assert "kalshi" in response.json()["providers"]


def test_invalid_provider_endpoint():

    response = client.get("/providers/unknown/markets")

    assert response.status_code == 404


def test_kalshi_endpoint():

    market = normalize_kalshi_market(SAMPLE_KALSHI_MARKET)

    with patch(
        "app.services.providers.kalshi.KalshiProvider.get_markets",
        new_callable=AsyncMock
    ) as mock_service:

        mock_service.return_value = [market]

        response = client.get("/providers/kalshi/markets")

        assert response.status_code == 200
        assert response.json()[0]["provider"] == "kalshi"


def test_all_providers_endpoint():

    market = normalize_kalshi_market(SAMPLE_KALSHI_MARKET)

    with patch(
        "app.services.providers.kalshi.KalshiProvider.get_markets",
        new_callable=AsyncMock
    ) as kalshi_mock:

        with patch(
            "app.services.providers.polymarket.PolymarketProvider.get_markets",
            new_callable=AsyncMock
        ) as poly_mock:

            kalshi_mock.return_value = [market]
            poly_mock.return_value = []

            response = client.get("/providers/all/markets")

            assert response.status_code == 200
            assert response.json()["total"] == 1


def test_partial_provider_failure():

    market = normalize_kalshi_market(SAMPLE_KALSHI_MARKET)

    with patch(
        "app.services.providers.kalshi.KalshiProvider.get_markets",
        new_callable=AsyncMock
    ) as kalshi_mock:

        with patch(
            "app.services.providers.polymarket.PolymarketProvider.get_markets",
            new_callable=AsyncMock
        ) as poly_mock:

            kalshi_mock.return_value = [market]
            poly_mock.side_effect = RuntimeError("Unavailable")

            response = client.get("/providers/all/markets")

            assert response.status_code == 200
            assert response.json()["total"] == 1
            assert "polymarket" in response.json()["errors"]