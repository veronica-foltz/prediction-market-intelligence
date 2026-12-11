import httpx

from datetime import datetime, timezone

from app.schemas.history import MarketHistory, PricePoint


PRICE_HISTORY_URL = (
    "https://data-api.polymarket.com/v2/prices-history"
)


async def get_price_history(
    token_id: str,
    interval: str = "1w",
    fidelity: int = 60
):

    params = {
        "token_id": token_id,
        "interval": interval,
        "bucket_seconds": fidelity * 60
    }

    history = []
    seen_cursors = set()

    async with httpx.AsyncClient(timeout=15.0) as client:

        while True:

            response = await client.get(
                PRICE_HISTORY_URL,
                params=params
            )

            response.raise_for_status()

            payload = response.json()

            for point in payload["data"]:

                history.append({
                    "t": point["timestamp"],
                    "p": point["price"]
                })

            pagination = payload.get("pagination", {})

            if not pagination.get("has_more"):
                break

            cursor = pagination.get("next_cursor")

            if not cursor or cursor in seen_cursors:
                raise ValueError("Invalid pagination cursor")

            seen_cursors.add(cursor)
            params["cursor"] = cursor

    return {"history": history}


def normalize_price_history(
    token_id: str,
    interval: str,
    raw_data: dict
) -> MarketHistory:

    prices = [
        PricePoint(
            timestamp=datetime.fromtimestamp(
                point["t"],
                tz=timezone.utc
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