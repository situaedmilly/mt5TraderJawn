"""Independent source-timestamp validation for paired SPY/MES observations."""
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal

@dataclass(frozen=True)
class SourceTimestampPair:
    spy_observed_at: datetime
    mes_observed_at: datetime
    max_skew_ms: Decimal

@dataclass(frozen=True)
class SynchronizationResult:
    accepted: bool
    skew_ms: Decimal
    max_skew_ms: Decimal
    reason: str

def _exact_skew_ms(left: datetime, right: datetime) -> Decimal:
    delta = abs(left - right)
    return Decimal(delta.days * 86_400_000 + delta.seconds * 1_000) + Decimal(delta.microseconds) / Decimal(1_000)

def evaluate_synchronization(pair: SourceTimestampPair) -> SynchronizationResult:
    for label, value in (("SPY", pair.spy_observed_at), ("MES", pair.mes_observed_at)):
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError(f"{label} timestamp must be timezone-aware")
    if pair.max_skew_ms < 0:
        raise ValueError("max_skew_ms cannot be negative")
    skew = _exact_skew_ms(pair.spy_observed_at, pair.mes_observed_at)
    accepted = skew <= pair.max_skew_ms
    return SynchronizationResult(accepted, skew, pair.max_skew_ms,
        "within_tolerance" if accepted else "source_timestamp_skew_exceeded")
