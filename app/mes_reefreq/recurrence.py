"""Parameterized recurrence statistics over evidence-backed event outcomes."""
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from typing import Literal

@dataclass(frozen=True)
class RecurrenceObservation:
    instrument: Literal["SPY", "MES"]
    event_key: str
    observed_at: datetime
    session_id: str
    contract_month: str | None
    direction: Literal["up", "down"]
    outcome: Literal["target_first", "adverse_first", "unresolved"]
    target_distance: Decimal
    adverse_distance: Decimal
    max_favorable_excursion: Decimal
    max_adverse_excursion: Decimal
    distance_unit: Literal["USD", "index_points"]
    evidence_id: str
    session_scope: str = "UNSPECIFIED"

    def __post_init__(self) -> None:
        if self.observed_at.tzinfo is None or self.observed_at.utcoffset() is None:
            raise ValueError("observed_at must be timezone-aware")
        if self.instrument not in ("SPY", "MES"):
            raise ValueError("instrument must be SPY or MES")
        if self.instrument == "MES" and not (self.contract_month or "").strip():
            raise ValueError("MES recurrence observations require contract_month")
        if self.instrument == "SPY" and self.contract_month is not None:
            raise ValueError("SPY recurrence observations cannot carry MES contract_month")
        if self.distance_unit != ("USD" if self.instrument == "SPY" else "index_points"):
            raise ValueError("distance_unit does not match instrument")
        if self.direction not in ("up", "down"):
            raise ValueError("direction must be up or down")
        if self.outcome not in ("target_first", "adverse_first", "unresolved"):
            raise ValueError("invalid first-passage outcome")
        if not all(x.strip() for x in (self.event_key, self.session_id, self.session_scope, self.evidence_id)):
            raise ValueError("event_key, session_id, and evidence_id are required")
        if min(self.target_distance, self.adverse_distance) <= 0:
            raise ValueError("target and adverse distances must be positive")
        if min(self.max_favorable_excursion, self.max_adverse_excursion) < 0:
            raise ValueError("excursions cannot be negative")

@dataclass(frozen=True)
class RecurrenceSummary:
    instrument: str
    event_key: str
    session_id: str
    session_scope: str
    contract_month: str | None
    direction: str
    target_distance: Decimal
    adverse_distance: Decimal
    distance_unit: str
    total_occurrences: int
    qualifying_window_occurrences: int
    recurrent: bool
    window_start: datetime | None
    window_end: datetime | None
    median_interarrival_seconds: Decimal | None
    target_first_count: int
    adverse_first_count: int
    unresolved_count: int
    mean_mfe: Decimal
    mean_mae: Decimal
    evidence_ids: tuple[str, ...]

def _seconds_decimal(delta) -> Decimal:
    return Decimal(delta.days * 86_400 + delta.seconds) + Decimal(delta.microseconds) / Decimal(1_000_000)

def _median_decimal(values: list[Decimal]) -> Decimal | None:
    if not values:
        return None
    ordered = sorted(values)
    n = len(ordered)
    mid = n // 2
    if n % 2:
        return ordered[mid]
    return (ordered[mid - 1] + ordered[mid]) / Decimal("2")

def analyze_recurrence(
    observations: list[RecurrenceObservation], *,
    analysis_window_seconds: Decimal,
    min_occurrences: int,
) -> tuple[RecurrenceSummary, ...]:
    """Find the densest recurrence cluster per exact instrument/event context.

    Window size and recurrence count are mandatory protocol inputs. Grouping
    prevents mixing instruments, sessions, contract months, directions,
    threshold distances, or measurement units. No edge threshold is inferred.
    """
    if analysis_window_seconds <= 0:
        raise ValueError("analysis_window_seconds must be positive")
    if min_occurrences < 2:
        raise ValueError("min_occurrences must be at least two")
    groups: dict[tuple, list[RecurrenceObservation]] = defaultdict(list)
    for item in observations:
        key = (item.instrument, item.event_key, item.session_id, item.session_scope, item.contract_month,
               item.direction, item.target_distance, item.adverse_distance, item.distance_unit)
        groups[key].append(item)
    summaries = []
    for key, items in groups.items():
        ordered = sorted(items, key=lambda x: x.observed_at)
        if any(a.observed_at == b.observed_at for a, b in zip(ordered, ordered[1:])):
            raise ValueError(f"duplicate recurrence timestamp for group {key}")
        if len({x.evidence_id for x in ordered}) != len(ordered):
            raise ValueError(f"duplicate evidence_id for group {key}")
        left = 0
        best_left, best_right = 0, 0
        for right, current in enumerate(ordered):
            while _seconds_decimal(current.observed_at - ordered[left].observed_at) > analysis_window_seconds:
                left += 1
            if right - left > best_right - best_left:
                best_left, best_right = left, right
        cluster = ordered[best_left:best_right + 1] if ordered else []
        intervals = [_seconds_decimal(b.observed_at - a.observed_at) for a, b in zip(ordered, ordered[1:])]
        outcomes = [x.outcome for x in ordered]
        mean_mfe = sum((x.max_favorable_excursion for x in ordered), Decimal("0")) / Decimal(len(ordered))
        mean_mae = sum((x.max_adverse_excursion for x in ordered), Decimal("0")) / Decimal(len(ordered))
        summaries.append(RecurrenceSummary(
            instrument=key[0], event_key=key[1], session_id=key[2], session_scope=key[3], contract_month=key[4],
            direction=key[5], target_distance=key[6], adverse_distance=key[7], distance_unit=key[8],
            total_occurrences=len(ordered), qualifying_window_occurrences=len(cluster),
            recurrent=len(cluster) >= min_occurrences,
            window_start=cluster[0].observed_at if cluster else None,
            window_end=cluster[-1].observed_at if cluster else None,
            median_interarrival_seconds=_median_decimal(intervals),
            target_first_count=outcomes.count("target_first"),
            adverse_first_count=outcomes.count("adverse_first"),
            unresolved_count=outcomes.count("unresolved"),
            mean_mfe=mean_mfe, mean_mae=mean_mae,
            evidence_ids=tuple(x.evidence_id for x in ordered),
        ))
    return tuple(sorted(summaries, key=lambda x: (x.instrument, x.event_key, x.session_id, x.session_scope, x.direction)))
