"""MES-versus-cash-index basis measurement with explicit session provenance."""
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal

@dataclass(frozen=True)
class BasisObservation:
    observed_at_index: datetime
    observed_at_mes: datetime
    cash_index_level: Decimal
    mes_price: Decimal
    contract_month: str
    index_source: str
    mes_source: str
    session_id_index: str
    session_id_mes: str
    max_skew_ms: Decimal

@dataclass(frozen=True)
class BasisResult:
    accepted: bool
    basis_index_points: Decimal | None
    skew_ms: Decimal
    reason: str
    contract_month: str

def measure_mes_basis(item: BasisObservation) -> BasisResult:
    for label, value in (("cash index", item.observed_at_index), ("MES", item.observed_at_mes)):
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError(f"{label} timestamp must be timezone-aware")
    if item.cash_index_level <= 0 or item.mes_price <= 0:
        raise ValueError("index and MES prices must be positive")
    if item.max_skew_ms < 0:
        raise ValueError("max_skew_ms cannot be negative")
    if not all(x.strip() for x in (item.contract_month, item.index_source, item.mes_source, item.session_id_index, item.session_id_mes)):
        raise ValueError("contract, source, and session provenance are required")
    delta = abs(item.observed_at_index - item.observed_at_mes)
    skew = Decimal(delta.days * 86_400_000 + delta.seconds * 1_000) + Decimal(delta.microseconds) / Decimal(1_000)
    if item.session_id_index != item.session_id_mes:
        return BasisResult(False, None, skew, "session_mismatch", item.contract_month)
    if skew > item.max_skew_ms:
        return BasisResult(False, None, skew, "source_timestamp_skew_exceeded", item.contract_month)
    return BasisResult(True, item.mes_price - item.cash_index_level, skew, "accepted", item.contract_month)
