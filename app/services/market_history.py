import httpx

from datetime import datetime, timezone

from app.schemas.history import MarketHistory, PricePoint

CLOB_API_URL = "https://clob.polymarket.com"


async def get_price_history(
    token_id: str,
    interval: str = "1w",
    fidelity: int = 60
):
    params = {
        "market": token_id,
        "interval": interval,
        "fidelity": fidelity
    }

    async with httpx.AsyncClient(timeout=15.0) as client:
        response = await client.get(
            f"{CLOB_API_URL}/prices-history",
            params=params
        )

        response.raise_for_status()

        return response.json()

def normalize_price_history(
    token_id: str,
    interval: str,
    raw_data: dict
) -> MarketHistory:

    prices = [
        PricePoint(
            timestamp=datetime.fromtimestamp(
                point["t"], tz=timezone.utc
            ),
            price=float(point["p"])
        )
        for point in raw_data["history"]
    ]

    prices.sort(key=lambda point: point.timestamp)

    return MarketHistory(
        token_id=token_id,
        interval=interval,
        prices=prices
    )

async def get_normalized_history(
    token_id: str,
    interval: str = "1w",
    fidelity: int = 60
) -> MarketHistory:

    raw_data = await get_price_history(
        token_id,
        interval,
        fidelity
    )

    return normalize_price_history(
        token_id,
        interval,
        raw_data
    )