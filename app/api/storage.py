from typing import List, Optional

import httpx

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query
)

from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from app.core.database import get_db
from app.models.market import MarketRecord

from app.schemas.storage import (
    StoredMarket,
    StoredSnapshot,
    CollectionResult
)

from app.services.providers.registry import get_provider
from app.services.market_storage import store_markets

from app.repositories.market import (
    list_markets,
    get_snapshots
)


router = APIRouter(
    prefix="/storage",
    tags=["Market Storage"]
)


@router.post(
    "/collect/{provider}",
    response_model=CollectionResult
)
async def collect_market_data(
    provider: str,
    limit: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db)
):

    try:
        service = get_provider(provider)

    except ValueError:
        raise HTTPException(
            status_code=404,
            detail="Unsupported market provider"
        )

    try:

        markets = await service.get_markets(limit)

    except httpx.TimeoutException:

        raise HTTPException(
            status_code=504,
            detail="Market provider timed out"
        )

    except (httpx.HTTPError, ValueError, KeyError, TypeError):

        raise HTTPException(
            status_code=502,
            detail="Unable to retrieve market data"
        )

    try:

        result = store_markets(db, markets)

    except SQLAlchemyError:

        raise HTTPException(
            status_code=500,
            detail="Database storage failed"
        )

    return {
        "provider": service.name,
        **result
    }


@router.get(
    "/markets",
    response_model=List[StoredMarket]
)
def retrieve_stored_markets(
    provider: Optional[str] = None,
    limit: int = Query(default=100, ge=1, le=1000),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db)
):

    return list_markets(
        db,
        provider,
        limit,
        offset
    )


@router.get(
    "/markets/{market_id}/snapshots",
    response_model=List[StoredSnapshot]
)
def retrieve_market_snapshots(
    market_id: int,
    limit: int = Query(default=100, ge=1, le=1000),
    db: Session = Depends(get_db)
):

    market = db.get(MarketRecord, market_id)

    if market is None:

        raise HTTPException(
            status_code=404,
            detail="Stored market not found"
        )

    return get_snapshots(
        db,
        market_id,
        limit
    )