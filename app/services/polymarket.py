import json
import logging

from app.services.market_requests import fetch_json, cached_markets

from app.schemas.market import Market, MarketOutcome
from app.quant.probability import calculate_implied_probability

logger = logging.getLogger(__name__)

GAMMA_API_URL = "https://gamma-api.polymarket.com"


async def get_active_markets(limit: int = 10):
    params = {
        "active": "true",
        "closed": "false",
        "limit": limit
    }

    data = await fetch_json(f"{GAMMA_API_URL}/markets", params)
    if not isinstance(data, list):
        raise ValueError("Invalid Polymarket market list")
    return data


def normalize_market(raw_market: dict) -> Market:

    outcomes = raw_market["outcomes"]
    prices = raw_market["outcomePrices"]

    token_ids = raw_market.get("clobTokenIds") or []

    if isinstance(token_ids, str):
        token_ids = json.loads(token_ids)

    if isinstance(outcomes, str):
        outcomes = json.loads(outcomes)

    if isinstance(prices, str):
        prices = json.loads(prices)

    if not isinstance(outcomes, list) or not isinstance(prices, list) or not outcomes:
        raise ValueError("Missing or invalid market outcomes")

    if len(outcomes) != len(prices):
        raise ValueError("Outcome and price counts do not match")

    if token_ids and len(token_ids) != len(outcomes):
        raise ValueError("Outcome and token counts do not match")
    
    market_outcomes = []

    for index, (name, price) in enumerate(zip(outcomes, prices)):
        price = float(price)

        token_id = (
            str(token_ids[index])
            if token_ids
            else None
        )

        market_outcomes.append(
            MarketOutcome(
                name=name,
                price=price,
                implied_probability=calculate_implied_probability(price),
                token_id=token_id
            )
        )

    return Market(
        id=str(raw_market["id"]),
        question=raw_market["question"],
        outcomes=market_outcomes,
        volume=float(raw_market.get("volume") or 0),
        liquidity=float(raw_market.get("liquidity") or 0),
        end_date=raw_market.get("endDate"),
        active=raw_market["active"],
        closed=raw_market["closed"]
    )

async def get_normalized_markets(limit: int = 10):
    async def load():
        raw_markets = await get_active_markets(min(limit * 2, 100))
        markets = []
        for raw in raw_markets:
            try:
                if not isinstance(raw, dict):
                    raise ValueError("Invalid market record")
                markets.append(normalize_market(raw))
            except (ValueError, KeyError, TypeError, IndexError, OverflowError):
                logger.warning("Skipping invalid Polymarket record", exc_info=True)
            if len(markets) >= limit:
                break
        if raw_markets and not markets:
            raise ValueError("No valid Polymarket records returned")
        return markets

    return await cached_markets("polymarket", limit, load)
