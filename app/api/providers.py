import asyncio
import httpx
import logging

from typing import List

from fastapi import APIRouter, HTTPException, Query

from app.schemas.market import Market
from app.services.providers.registry import (
    get_provider,
    list_providers
)


logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/providers",
    tags=["Market Providers"]
)


@router.get("/")
def retrieve_providers():

    return {
        "providers": list_providers()
    }


@router.get("/all/markets")
async def retrieve_all_provider_markets(
    limit: int = Query(default=10, ge=1, le=100)
):

    names = list_providers()

    results = await asyncio.gather(
        *[
            get_provider(name).get_markets(limit)
            for name in names
        ],
        return_exceptions=True
    )

    markets = []
    errors = {}

    for name, result in zip(names, results):

        if isinstance(result, Exception):
            errors[name] = "Provider unavailable"
        else:
            markets.extend(result)

    if len(errors) == len(names):
        raise HTTPException(
            status_code=502,
            detail="All market providers unavailable"
        )

    return {
        "total": len(markets),
        "providers": names,
        "markets": markets,
        "errors": errors
    }


@router.get(
    "/{provider}/markets",
    response_model=List[Market]
)
async def retrieve_provider_markets(
    provider: str,
    limit: int = Query(default=10, ge=1, le=100)
):

    try:
        service = get_provider(provider)

    except ValueError:
        raise HTTPException(
            status_code=404,
            detail="Unsupported market provider"
        )

    try:
        return await service.get_markets(limit)

    except httpx.TimeoutException:
        logger.warning("Market provider %s timed out", provider, exc_info=True)
        raise HTTPException(
            status_code=504,
            detail="Market provider timed out"
        )

    except (httpx.HTTPError, ValueError, KeyError, TypeError):
        logger.warning("Market provider %s unavailable", provider, exc_info=True)
        raise HTTPException(
            status_code=502,
            detail="Unable to retrieve provider data"
        )
