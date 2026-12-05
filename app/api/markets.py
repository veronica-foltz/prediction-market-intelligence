import httpx

from fastapi import APIRouter, HTTPException, Query

from app.schemas.market import Market
from app.services.polymarket import get_normalized_markets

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