"""Evidence-only REEFREQUENCY event model for MES.

This records structural observations; it does not generate trade signals.
Event labels must be supplied by an upstream observer using documented
criteria. No hidden thresholds or directional assumptions are introduced.
"""
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from enum import Enum
from typing import Optional

class EventKind(str, Enum):
    TOUCH = "touch"
    BREAK = "break"
    ACCEPTANCE = "acceptance"
    WALL_WEAKENING = "wall_weakening"
    CORRIDOR_OPEN = "corridor_open"
    DISPLACEMENT = "displacement"
    REJECTION = "rejection"
    RECLAIM = "reclaim"
    RESET = "reset"

@dataclass(frozen=True)
class StructuralObservation:
    observed_at: datetime
    kind: EventKind
    price: Decimal
    reference_level: Optional[Decimal] = None
    source: str = ""
    evidence_id: str = ""
    direction: Optional[str] = None

    def __post_init__(self) -> None:
        if self.observed_at.tzinfo is None or self.observed_at.utcoffset() is None:
            raise ValueError("observed_at must be timezone-aware")
        if self.price <= 0:
            raise ValueError("observed price must be positive")
        if self.reference_level is not None and self.reference_level <= 0:
            raise ValueError("reference_level must be positive")
        if not isinstance(self.kind, EventKind):
            raise ValueError("kind must be an EventKind")
        if not self.source.strip() or not self.evidence_id.strip():
            raise ValueError("source and evidence_id are required")
        if self.direction not in (None, "up", "down"):
            raise ValueError("direction must be up, down, or None")
        if self.kind in (EventKind.BREAK, EventKind.ACCEPTANCE, EventKind.DISPLACEMENT) and self.direction is None:
            raise ValueError(f"{self.kind.value} requires an explicit direction")

@dataclass(frozen=True)
class EventAssessment:
    status: str
    ordered_events: tuple[str, ...]
    missing_events: tuple[str, ...]
    direction: Optional[str]
    first_event_at: Optional[datetime]
    last_event_at: Optional[datetime]
    evidence_ids: tuple[str, ...]

# Structural sequence drawn from the source doctrine. REJECTION/RECLAIM are
# retained as distinct observations; they do not silently replace acceptance.
CORE_SEQUENCE = (
    EventKind.TOUCH,
    EventKind.BREAK,
    EventKind.ACCEPTANCE,
    EventKind.WALL_WEAKENING,
    EventKind.CORRIDOR_OPEN,
    EventKind.DISPLACEMENT,
)

def assess_structural_sequence(observations: list[StructuralObservation]) -> EventAssessment:
    if not observations:
        return EventAssessment("incomplete", (), tuple(x.value for x in CORE_SEQUENCE), None, None, None, ())
    ordered = sorted(observations, key=lambda item: item.observed_at)
    directions = {item.direction for item in ordered if item.direction is not None}
    if len(directions) > 1:
        return EventAssessment("contradictory", tuple(x.kind.value for x in ordered), (), None,
                               ordered[0].observed_at, ordered[-1].observed_at,
                               tuple(x.evidence_id for x in ordered))
    seen = {item.kind for item in ordered}
    missing = tuple(kind.value for kind in CORE_SEQUENCE if kind not in seen)
    # Sequence ordering is checked against the first occurrence of each event.
    positions = [next((i for i, item in enumerate(ordered) if item.kind == kind), None) for kind in CORE_SEQUENCE]
    present_positions = [p for p in positions if p is not None]
    if any(a >= b for a, b in zip(present_positions, present_positions[1:])):
        status = "out_of_order"
    elif missing:
        status = "incomplete"
    else:
        status = "structurally_observed"
    return EventAssessment(status, tuple(x.kind.value for x in ordered), missing,
                           next(iter(directions), None), ordered[0].observed_at,
                           ordered[-1].observed_at, tuple(x.evidence_id for x in ordered))
