import pytest

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.database import Base

from app.models.market import MarketRecord
from app.models.snapshot import MarketSnapshot

from app.schemas.market import Market, MarketOutcome

from app.services.market_storage import store_markets

from app.repositories.market import (
    get_market,
    list_markets,
    get_snapshots
)


@pytest.fixture
def db():

    engine = create_engine("sqlite:///:memory:")

    Base.metadata.create_all(engine)

    Session = sessionmaker(bind=engine)

    session = Session()

    try:
        yield session
    finally:
        session.close()
        engine.dispose()


@pytest.fixture
def sample_market():

    return Market(
        id="123",
        provider="polymarket",
        question="Will inflation fall below 3%?",
        outcomes=[
            MarketOutcome(
                name="Yes",
                price=0.65,
                implied_probability=0.65
            ),
            MarketOutcome(
                name="No",
                price=0.35,
                implied_probability=0.35
            )
        ],
        volume=10000,
        liquidity=5000,
        active=True,
        closed=False
    )


def test_store_market(db, sample_market):

    result = store_markets(db, [sample_market])

    assert result["markets_processed"] == 1
    assert result["snapshots_created"] == 2

    assert db.query(MarketRecord).count() == 1


def test_store_snapshots(db, sample_market):

    store_markets(db, [sample_market])

    assert db.query(MarketSnapshot).count() == 2


def test_duplicate_market_prevention(db, sample_market):

    store_markets(db, [sample_market])
    store_markets(db, [sample_market])

    assert db.query(MarketRecord).count() == 1
    assert db.query(MarketSnapshot).count() == 4


def test_update_market(db, sample_market):

    store_markets(db, [sample_market])

    sample_market.volume = 20000

    store_markets(db, [sample_market])

    record = get_market(
        db,
        "polymarket",
        "123"
    )

    assert record.volume == 20000


def test_provider_filter(db, sample_market):

    store_markets(db, [sample_market])

    assert len(list_markets(db, "polymarket")) == 1
    assert len(list_markets(db, "kalshi")) == 0


def test_retrieve_snapshots(db, sample_market):

    store_markets(db, [sample_market])

    record = get_market(
        db,
        "polymarket",
        "123"
    )

    snapshots = get_snapshots(db, record.id)

    assert len(snapshots) == 2


def test_provider_market_identity(db, sample_market):

    store_markets(db, [sample_market])

    sample_market.provider = "kalshi"

    store_markets(db, [sample_market])

    assert db.query(MarketRecord).count() == 2


def test_empty_collection(db):

    result = store_markets(db, [])

    assert result["markets_processed"] == 0
    assert result["snapshots_created"] == 0