from sqlalchemy import (
    Column,
    Integer,
    String,
    Boolean,
    Float,
    DateTime,
    UniqueConstraint,
    func
)

from sqlalchemy.orm import relationship

from app.core.database import Base


class MarketRecord(Base):

    __tablename__ = "markets"

    __table_args__ = (
        UniqueConstraint(
            "provider",
            "external_id",
            name="uq_provider_market"
        ),
    )

    id = Column(Integer, primary_key=True)

    external_id = Column(String, nullable=False)
    provider = Column(String, nullable=False, index=True)
    question = Column(String, nullable=False)

    ticker = Column(String, nullable=True)
    category = Column(String, nullable=True)

    volume = Column(Float, nullable=True)
    liquidity = Column(Float, nullable=True)

    active = Column(Boolean, default=True)
    closed = Column(Boolean, default=False)

    end_date = Column(String, nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )

    snapshots = relationship(
        "MarketSnapshot",
        back_populates="market",
        cascade="all, delete-orphan"
    )