"""Persistent retrospective GOLDMICRO trade reconstruction record."""
from datetime import datetime, timezone
from uuid import UUID, uuid4

from sqlalchemy import DateTime, String, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class GoldmicroAutopsy(Base):
    __tablename__ = "goldmicro_autopsies"
    __table_args__ = (
        UniqueConstraint(
            "source",
            "source_trade_id",
            name="uq_goldmicro_autopsies_source_trade",
        ),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    source: Mapped[str] = mapped_column(String(80), nullable=False)
    source_trade_id: Mapped[str] = mapped_column(String(160), nullable=False)
    broker_symbol: Mapped[str] = mapped_column(String(80), nullable=False)
    reference_symbol: Mapped[str] = mapped_column(String(80), nullable=False, default="GC=F")
    direction: Mapped[str] = mapped_column(String(12), nullable=False)
    payload_sha256: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    source_payload: Mapped[dict] = mapped_column(JSONB, nullable=False)
    trading_case: Mapped[dict] = mapped_column(JSONB, nullable=False)

    # Identity of the authenticated principal that first committed this evidence.
    ingested_by_subject: Mapped[str | None] = mapped_column(String(200), nullable=True)
    ingested_by_issuer: Mapped[str | None] = mapped_column(String(255), nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
