from datetime import datetime, timezone
from uuid import UUID, uuid4

from sqlalchemy import DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class ProposalReview(Base):
    """Human review decision with the verified identity that submitted it."""

    __tablename__ = "proposal_reviews"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    proposal_id: Mapped[UUID] = mapped_column(
        ForeignKey("trade_proposals.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    decision: Mapped[str] = mapped_column(String(20), nullable=False)
    decision_time: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    review_note: Mapped[str | None] = mapped_column(Text, nullable=True)
    reviewer_subject: Mapped[str | None] = mapped_column(String(200), nullable=True)
    reviewer_role: Mapped[str | None] = mapped_column(String(80), nullable=True)
    reviewer_issuer: Mapped[str | None] = mapped_column(String(255), nullable=True)
