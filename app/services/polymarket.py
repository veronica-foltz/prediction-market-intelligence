import httpx
import json

from app.schemas.market import Market, MarketOutcome
from app.quant.probability import calculate_implied_probability

GAMMA_API_URL = "https://gamma-api.polymarket.com"


async def get_active_markets(limit: int = 10):
    params = {
        "active": "true",
        "closed": "false",
        "limit": limit
    }

    async with httpx.AsyncClient(timeout=15.0) as client:
        response = await client.get(
            f"{GAMMA_API_URL}/markets",
            params=params
        )

        response.raise_for_status()

        return response.json()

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
    raw_markets = await get_active_markets(limit)

    return [
        normalize_market(market)
        for market in raw_markets
    ]