"""Normalized market-data record contract and fail-closed batch validation."""
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from enum import Enum

class Instrument(str, Enum):
    SPY = "SPY"
    SPX = "SPX"
    MES = "MES"

class MarketEventType(str, Enum):
    TRADE = "trade"
    QUOTE = "quote"
    DEPTH = "depth"
    INDEX = "index"

@dataclass(frozen=True)
class MarketDataRecord:
    instrument: Instrument
    event_type: MarketEventType
    event_at: datetime
    received_at: datetime
    source: str
    event_id: str
    session_id: str
    contract_month: str | None = None
    price: Decimal | None = None
    bid: Decimal | None = None
    ask: Decimal | None = None
    size: Decimal | None = None
    side: str | None = None
    depth_level: int | None = None

    def __post_init__(self) -> None:
        for label, value in (("event_at", self.event_at), ("received_at", self.received_at)):
            if value.tzinfo is None or value.utcoffset() is None:
                raise ValueError(f"{label} must be timezone-aware")
        if self.received_at < self.event_at:
            raise ValueError("received_at cannot precede event_at")
        if not all(x.strip() for x in (self.source, self.event_id, self.session_id)):
            raise ValueError("source, event_id, and session_id are required")
        if self.instrument == Instrument.MES and not (self.contract_month or "").strip():
            raise ValueError("MES records require an explicit contract_month")
        if self.instrument != Instrument.MES and self.contract_month is not None:
            raise ValueError("contract_month is only valid for MES records")
        if self.event_type == MarketEventType.TRADE:
            if self.price is None or self.price <= 0 or self.size is None or self.size <= 0:
                raise ValueError("trade requires positive price and size")
        elif self.event_type == MarketEventType.QUOTE:
            if self.bid is None or self.ask is None or self.bid <= 0 or self.ask <= 0 or self.bid > self.ask:
                raise ValueError("quote requires positive, non-crossed bid and ask")
        elif self.event_type == MarketEventType.INDEX:
            if self.instrument != Instrument.SPX or self.price is None or self.price <= 0:
                raise ValueError("index event requires SPX instrument and positive index price")
        elif self.event_type == MarketEventType.DEPTH:
            if self.price is None or self.price <= 0 or self.size is None or self.size < 0:
                raise ValueError("depth requires positive price and non-negative size")
            if self.side not in ("bid", "ask") or self.depth_level is None or self.depth_level < 1:
                raise ValueError("depth requires side and one-based depth_level")

def validate_market_batch(records: list[MarketDataRecord], *, max_delivery_lag_ms: Decimal) -> tuple[MarketDataRecord, ...]:
    """Validate uniqueness and delivery latency; reject the entire batch on defects."""
    if max_delivery_lag_ms < 0:
        raise ValueError("max_delivery_lag_ms cannot be negative")
    seen: set[tuple[str, str]] = set()
    for record in records:
        key = (record.source, record.event_id)
        if key in seen:
            raise ValueError(f"duplicate source event: {key}")
        seen.add(key)
        lag = record.received_at - record.event_at
        lag_ms = Decimal(lag.days * 86_400_000 + lag.seconds * 1_000) + Decimal(lag.microseconds) / Decimal(1_000)
        if lag_ms > max_delivery_lag_ms:
            raise ValueError(f"delivery lag exceeded for {record.event_id}: {lag_ms}ms")
    return tuple(records)
