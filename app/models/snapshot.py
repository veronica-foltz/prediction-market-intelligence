from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    DateTime,
    ForeignKey,
    func
)

from sqlalchemy.orm import relationship

from app.core.database import Base


class MarketSnapshot(Base):

    __tablename__ = "market_snapshots"

    id = Column(Integer, primary_key=True)

    market_id = Column(
        Integer,
        ForeignKey("markets.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    outcome = Column(String, nullable=False)
    token_id = Column(String, nullable=True)

    price = Column(Float, nullable=False)
    implied_probability = Column(Float, nullable=False)

    volume = Column(Float, nullable=True)
    liquidity = Column(Float, nullable=True)

    captured_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        index=True
    )

    market = relationship(
        "MarketRecord",
        back_populates="snapshots"
    )