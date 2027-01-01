"""Provenance-bound dated MES session windows; provisional hours never masquerade as final."""
from dataclasses import dataclass
from datetime import datetime
from enum import Enum


class ScheduleStatus(str, Enum):
    PROVISIONAL = "provisional"
    FINAL = "final"


@dataclass(frozen=True)
class SessionWindow:
    session_id: str
    session_scope: str
    opens_at: datetime
    closes_at: datetime
    status: ScheduleStatus
    source_url: str
    source_as_of: datetime
    retrieved_at: datetime
    product: str = "MES"

    def __post_init__(self) -> None:
        for label, value in (
            ("opens_at", self.opens_at), ("closes_at", self.closes_at),
            ("source_as_of", self.source_as_of), ("retrieved_at", self.retrieved_at),
        ):
            if value.tzinfo is None or value.utcoffset() is None:
                raise ValueError(f"{label} must be timezone-aware")
        if not isinstance(self.status, ScheduleStatus):
            raise ValueError("status must be a ScheduleStatus value")
        if not self.session_id.strip() or not self.session_scope.strip() or not self.product.strip():
            raise ValueError("session identity, scope, and product are required")
        if self.closes_at <= self.opens_at:
            raise ValueError("session close must be after open")
        if not self.source_url.startswith("https://"):
            raise ValueError("an HTTPS source URL is required")
        if self.source_as_of > self.retrieved_at:
            raise ValueError("source_as_of cannot be later than retrieved_at")


@dataclass(frozen=True)
class SessionResolution:
    accepted: bool
    session_id: str | None
    session_scope: str | None
    status: ScheduleStatus | None
    reason: str
    source_url: str | None
    source_as_of: datetime | None


def resolve_session(
    at: datetime,
    schedule: list[SessionWindow],
    *,
    product: str = "MES",
    require_final: bool = True,
) -> SessionResolution:
    """Resolve an instant against explicit dated windows; no inferred calendar rules."""
    if at.tzinfo is None or at.utcoffset() is None:
        raise ValueError("selection timestamp must be timezone-aware")
    relevant = [item for item in schedule if item.product == product]
    ordered = sorted(relevant, key=lambda item: item.opens_at)
    for left, right in zip(ordered, ordered[1:]):
        if left.closes_at > right.opens_at:
            raise ValueError("session schedule contains overlapping windows")
    matches = [item for item in relevant if item.opens_at <= at < item.closes_at]
    if not matches:
        return SessionResolution(False, None, None, None, "outside_published_session", None, None)
    if len(matches) != 1:
        return SessionResolution(False, None, None, None, "ambiguous_session", None, None)
    selected = matches[0]
    if require_final and selected.status is not ScheduleStatus.FINAL:
        return SessionResolution(
            False, selected.session_id, selected.session_scope, selected.status,
            "session_hours_provisional", selected.source_url, selected.source_as_of,
        )
    return SessionResolution(
        True, selected.session_id, selected.session_scope, selected.status,
        "resolved", selected.source_url, selected.source_as_of,
    )
