"""Offline regression tests for transient errors and partial provider data."""

import asyncio
from unittest.mock import AsyncMock, patch

import httpx
import pytest

from app.services import market_requests
from app.services.polymarket import get_normalized_markets
from app.services.providers.kalshi import KalshiProvider


@pytest.fixture(autouse=True)
def empty_cache():
    market_requests._cache.clear()
    yield
    market_requests._cache.clear()


POLY = {
    "id": "good", "question": "Example market", "outcomes": '["Yes", "No"]',
    "outcomePrices": '["0.6", "0.4"]', "active": True, "closed": False,
}
KALSHI = {
    "ticker": "GOOD", "title": "Example market", "last_price_dollars": "0.6",
    "status": "active", "market_type": "binary",
}


def test_malformed_polymarket_record_does_not_break_valid_records():
    with patch("app.services.polymarket.get_active_markets", new_callable=AsyncMock) as fetch:
        fetch.return_value = [{"id": "invalid"}, POLY]
        result = asyncio.run(get_normalized_markets(1))
        assert [market.id for market in result] == ["good"]
        assert asyncio.run(get_normalized_markets(1))[0].id == "good"
        fetch.assert_awaited_once()


def test_all_invalid_polymarket_records_are_not_silent_success():
    with patch("app.services.polymarket.get_active_markets", new_callable=AsyncMock) as fetch:
        fetch.return_value = [{"id": "invalid"}]
        with pytest.raises(ValueError, match="No valid Polymarket"):
            asyncio.run(get_normalized_markets(1))
        assert not market_requests._cache


def test_malformed_kalshi_record_does_not_break_valid_records():
    with patch("app.services.providers.kalshi.fetch_json", new_callable=AsyncMock) as fetch:
        fetch.return_value = {"markets": [{"last_price_dollars": "bad"}, KALSHI]}
        result = asyncio.run(KalshiProvider().get_markets(1))
        assert [market.id for market in result] == ["GOOD"]
        assert result[0].provider == "kalshi"


def test_cache_expires_and_isolated_by_provider_and_limit():
    load = AsyncMock(return_value=["market"])
    with patch("app.services.market_requests.monotonic", return_value=1) as clock:
        assert asyncio.run(market_requests.cached_markets("poly", 30, load)) == ["market"]
        asyncio.run(market_requests.cached_markets("poly", 30, load))
        assert load.await_count == 1
        asyncio.run(market_requests.cached_markets("other", 30, load))
        asyncio.run(market_requests.cached_markets("poly", 10, load))
        assert load.await_count == 3
        clock.return_value = 32
        asyncio.run(market_requests.cached_markets("poly", 30, load))
        assert load.await_count == 4


def test_retry_transient_failure_once():
    request = httpx.Request("GET", "https://example.com/markets")
    response = httpx.Response(200, json=[POLY], request=request)
    with patch("app.services.market_requests.httpx.AsyncClient") as client:
        get = client.return_value.__aenter__.return_value.get
        get.side_effect = [httpx.ReadTimeout("slow", request=request), response]
        with patch("app.services.market_requests.asyncio.sleep", new_callable=AsyncMock):
            assert asyncio.run(market_requests.fetch_json(str(request.url), {})) == [POLY]
        assert get.await_count == 2


def test_no_retry_for_permanent_error():
    request = httpx.Request("GET", "https://example.com/markets")
    with patch("app.services.market_requests.httpx.AsyncClient") as client:
        get = client.return_value.__aenter__.return_value.get
        get.return_value = httpx.Response(400, request=request)
        with pytest.raises(httpx.HTTPStatusError):
            asyncio.run(market_requests.fetch_json(str(request.url), {}))
        assert get.await_count == 1
