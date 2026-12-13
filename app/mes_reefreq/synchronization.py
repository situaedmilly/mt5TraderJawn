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

def evaluate_synchronization(pair: SourceTimestampPair) -> SynchronizationResult:
    for label, value in (("SPY", pair.spy_observed_at), ("MES", pair.mes_observed_at)):
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError(f"{label} timestamp must be timezone-aware")
    if pair.max_skew_ms < 0:
        raise ValueError("max_skew_ms cannot be negative")
    skew = Decimal(str(abs((pair.spy_observed_at - pair.mes_observed_at).total_seconds()) * 1000))
    accepted = skew <= pair.max_skew_ms
    return SynchronizationResult(
        accepted=accepted, skew_ms=skew, max_skew_ms=pair.max_skew_ms,
        reason="within_tolerance" if accepted else "source_timestamp_skew_exceeded",
    )
