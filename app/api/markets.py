import httpx

from fastapi import APIRouter, HTTPException, Query

from app.schemas.market import Market
from app.services.polymarket import get_normalized_markets

from typing import Literal

from app.schemas.history import MarketHistory, HistoricalAnalysis
from app.services.market_history import get_normalized_history

from app.quant.time_series import (
    calculate_absolute_change,
    calculate_percentage_change,
    calculate_sma,
    calculate_ema,
    calculate_volatility
)

router = APIRouter(
    prefix="/markets",
    tags=["Market Intelligence"]
)


@router.get("/active", response_model=list[Market])
async def retrieve_active_markets(
    limit: int = Query(default=10, ge=1, le=100)
):
    try:
        return await get_normalized_markets(limit)

    except httpx.TimeoutException:
        raise HTTPException(
            status_code=504,
            detail="Market data provider timed out"
        )

    except httpx.HTTPError:
        raise HTTPException(
            status_code=502,
            detail="Unable to retrieve market data"
        )

    except (ValueError, KeyError, TypeError):
        raise HTTPException(
            status_code=502,
            detail="Invalid market data received"
        )

@router.get("/history/{token_id}", response_model=MarketHistory)
async def retrieve_market_history(
    token_id: str,
    interval: Literal["1h", "6h", "1d", "1w", "1m", "max"] = "1w",
    fidelity: int = Query(default=60, ge=1)
):
    try:
        return await get_normalized_history(
            token_id, interval, fidelity
        )

    except httpx.TimeoutException:
        raise HTTPException(504, "Market provider timed out")

    except (httpx.HTTPError, ValueError, KeyError, TypeError) as error:
        print(f"Market history error: {error!r}")

        if isinstance(error, httpx.HTTPStatusError):
            print(f"Provider response: {error.response.text}")

        raise HTTPException(
            status_code=502,
            detail="Unable to retrieve market history"
        )

@router.get("/analysis/{token_id}", response_model=HistoricalAnalysis)
async def analyze_market_history(
    token_id: str,
    interval: Literal["1h", "6h", "1d", "1w", "1m", "max"] = "1w",
    window: int = Query(default=5, ge=1, le=1000),
    fidelity: int = Query(default=60, ge=1)
):
    history = await retrieve_market_history(
        token_id, interval, fidelity
    )

    prices = [point.price for point in history.prices]

    if len(prices) < max(window, 3):
        raise HTTPException(
            status_code=422,
            detail="Insufficient historical observations"
        )

    return HistoricalAnalysis(
        token_id=token_id,
        interval=interval,
        observations=len(prices),
        starting_price=prices[0],
        current_price=prices[-1],
        absolute_change=calculate_absolute_change(prices),
        percentage_change=(
            calculate_percentage_change(prices)
            if prices[0] != 0 else None
        ),
        sma=calculate_sma(prices, window),
        ema=calculate_ema(prices, window),
        volatility=calculate_volatility(prices),
        window=window
    )