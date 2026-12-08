from typing import List

from sqlalchemy.orm import Session

from app.schemas.market import Market

from app.repositories.market import (
    upsert_market,
    create_snapshots
)


def store_markets(
    db: Session,
    markets: List[Market]
) -> dict:

    market_count = 0
    snapshot_count = 0

    try:

        for market in markets:

            record = upsert_market(db, market)

            snapshot_count += create_snapshots(
                db,
                record,
                market
            )

            market_count += 1

        db.commit()

    except Exception:

        db.rollback()
        raise

    return {
        "markets_processed": market_count,
        "snapshots_created": snapshot_count
    }