from typing import List, Optional

import logging

from app.services.market_requests import cached_markets, fetch_json

from app.schemas.market import Market, MarketOutcome
from app.services.providers.base import MarketProvider
from app.quant.probability import calculate_implied_probability


logger = logging.getLogger(__name__)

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

        async def load():
            data = await fetch_json(
                f"{KALSHI_API_URL}/markets",
                {"limit": min(limit * 2, 100), "status": "open"},
            )
            if not isinstance(data, dict) or not isinstance(data.get("markets"), list):
                raise ValueError("Invalid Kalshi market list")
            markets = []
            for raw in data["markets"]:
                try:
                    if not isinstance(raw, dict):
                        raise ValueError("Invalid market record")
                    if raw.get("market_type", "binary") != "binary":
                        continue
                    if raw.get("last_price_dollars") in (None, ""):
                        continue
                    markets.append(normalize_kalshi_market(raw))
                except (ValueError, KeyError, TypeError, OverflowError):
                    logger.warning("Skipping invalid Kalshi record", exc_info=True)
                if len(markets) >= limit:
                    break
            return markets

        return await cached_markets("kalshi", limit, load)
