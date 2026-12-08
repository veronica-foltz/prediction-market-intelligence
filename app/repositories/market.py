from typing import Optional, List

from sqlalchemy.orm import Session

from app.models.market import MarketRecord
from app.models.snapshot import MarketSnapshot
from app.schemas.market import Market


def get_market(
    db: Session,
    provider: str,
    external_id: str
) -> Optional[MarketRecord]:

    return db.query(MarketRecord).filter(
        MarketRecord.provider == provider,
        MarketRecord.external_id == external_id
    ).first()


def upsert_market(
    db: Session,
    market: Market
) -> MarketRecord:

    record = get_market(
        db,
        market.provider,
        market.id
    )

    if record is None:

        record = MarketRecord(
            provider=market.provider,
            external_id=market.id
        )

        db.add(record)

    record.question = market.question
    record.ticker = market.ticker
    record.category = market.category
    record.volume = market.volume
    record.liquidity = market.liquidity
    record.active = market.active
    record.closed = market.closed
    record.end_date = market.end_date

    db.flush()

    return record


def create_snapshots(
    db: Session,
    record: MarketRecord,
    market: Market
) -> int:

    snapshots = []

    for outcome in market.outcomes:

        snapshot = MarketSnapshot(
            market_id=record.id,
            outcome=outcome.name,
            token_id=outcome.token_id,
            price=outcome.price,
            implied_probability=outcome.implied_probability,
            volume=market.volume,
            liquidity=market.liquidity
        )

        snapshots.append(snapshot)

    db.add_all(snapshots)

    return len(snapshots)


def list_markets(
    db: Session,
    provider: Optional[str] = None,
    limit: int = 100,
    offset: int = 0
) -> List[MarketRecord]:

    query = db.query(MarketRecord)

    if provider:
        query = query.filter(
            MarketRecord.provider == provider
        )

    return query.order_by(
        MarketRecord.id
    ).offset(offset).limit(limit).all()


def get_snapshots(
    db: Session,
    market_id: int,
    limit: int = 100
) -> List[MarketSnapshot]:

    return db.query(MarketSnapshot).filter(
        MarketSnapshot.market_id == market_id
    ).order_by(
        MarketSnapshot.captured_at.desc(),
        MarketSnapshot.id.desc()
    ).limit(limit).all()