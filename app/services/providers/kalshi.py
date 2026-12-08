from typing import List, Optional

import httpx

from app.schemas.market import Market, MarketOutcome
from app.services.providers.base import MarketProvider
from app.quant.probability import calculate_implied_probability


KALSHI_API_URL = "https://external-api.kalshi.com/trade-api/v2"


def optional_float(value) -> Optional[float]:
    if value is None or value == "":
        return None

    return float(value)


def normalize_kalshi_market(raw: dict) -> Market:

    yes_price = optional_float(raw.get("last_price_dollars"))

    if yes_price is None:
        raise ValueError("Market price unavailable")

    no_price = 1.0 - yes_price

    status = raw.get("status", "")
    ticker = raw["ticker"]

    return Market(
        id=ticker,
        ticker=ticker,
        question=(
            raw.get("title")
            or raw.get("yes_sub_title")
            or ticker
        ),
        outcomes=[
            MarketOutcome(
                name="Yes",
                price=yes_price,
                implied_probability=calculate_implied_probability(
                    yes_price
                )
            ),
            MarketOutcome(
                name="No",
                price=no_price,
                implied_probability=calculate_implied_probability(
                    no_price
                )
            )
        ],
        volume=optional_float(raw.get("volume_fp")),
        liquidity=None,
        end_date=raw.get("close_time"),
        active=status in ("active", "open"),
        closed=status in ("closed", "determined", "finalized"),
        provider="kalshi",
        category=raw.get("category")
    )


class KalshiProvider(MarketProvider):

    @property
    def name(self) -> str:
        return "kalshi"

    async def get_markets(
        self,
        limit: int = 10
    ) -> List[Market]:

        params = {
            "limit": limit,
            "status": "open"
        }

        async with httpx.AsyncClient(timeout=15.0) as client:

            response = await client.get(
                f"{KALSHI_API_URL}/markets",
                params=params
            )

            response.raise_for_status()

            data = response.json()

        markets = []

        for raw in data["markets"]:

            if raw.get("market_type", "binary") != "binary":
                continue

            if raw.get("last_price_dollars") in (None, ""):
                continue

            markets.append(normalize_kalshi_market(raw))

        return markets