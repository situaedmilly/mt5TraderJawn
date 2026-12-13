"""First-passage outcome measurement; explicit thresholds, no signal generation."""
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from typing import Literal

@dataclass(frozen=True)
class PriceSample:
    observed_at: datetime
    price: Decimal
    source: str
    evidence_id: str

    def __post_init__(self) -> None:
        if self.observed_at.tzinfo is None or self.observed_at.utcoffset() is None:
            raise ValueError("sample timestamp must be timezone-aware")
        if self.price <= 0:
            raise ValueError("sample price must be positive")
        if not self.source.strip() or not self.evidence_id.strip():
            raise ValueError("source and evidence_id are required")

@dataclass(frozen=True)
class FirstPassageResult:
    outcome: Literal["target_first", "adverse_first", "unresolved"]
    direction: Literal["up", "down"]
    baseline: Decimal
    target_distance: Decimal
    adverse_distance: Decimal
    target_level: Decimal
    adverse_level: Decimal
    max_favorable_excursion: Decimal
    max_adverse_excursion: Decimal
    samples_examined: int
    first_passage_at: datetime | None
    first_passage_evidence_id: str | None

def evaluate_first_passage(
    samples: list[PriceSample], *, baseline: Decimal,
    direction: Literal["up", "down"], target_distance: Decimal,
    adverse_distance: Decimal,
) -> FirstPassageResult:
    """Measure which explicit barrier is reached first along ordered price samples.

    Input must be tick/trade observations or another path with known ordering.
    OHLC bars are not accepted as an intrabar path because high/low order is unknown.
    Thresholds are supplied by the research protocol; none are inferred here.
    """
    if direction not in ("up", "down"):
        raise ValueError("direction must be up or down")
    if baseline <= 0 or target_distance <= 0 or adverse_distance <= 0:
        raise ValueError("baseline and both distances must be positive")
    ordered = list(samples)
    if any(a.observed_at >= b.observed_at for a, b in zip(ordered, ordered[1:])):
        raise ValueError("samples must be strictly chronological; duplicates are rejected")
    sign = Decimal("1") if direction == "up" else Decimal("-1")
    target_level = baseline + sign * target_distance
    adverse_level = baseline - sign * adverse_distance
    mfe = Decimal("0")
    mae = Decimal("0")
    outcome = "unresolved"
    passage_at = None
    passage_id = None
    examined = 0
    for sample in ordered:
        examined += 1
        signed_move = (sample.price - baseline) * sign
        mfe = max(mfe, signed_move)
        mae = max(mae, -signed_move)
        if outcome == "unresolved" and signed_move >= target_distance:
            outcome, passage_at, passage_id = "target_first", sample.observed_at, sample.evidence_id
        elif outcome == "unresolved" and signed_move <= -adverse_distance:
            outcome, passage_at, passage_id = "adverse_first", sample.observed_at, sample.evidence_id
    return FirstPassageResult(
        outcome, direction, baseline, target_distance, adverse_distance,
        target_level, adverse_level, mfe, mae, examined, passage_at, passage_id,
    )
