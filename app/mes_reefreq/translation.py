"""Paired-observation SPY-to-MES level translation; never emits trade signals."""
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP
from typing import Any
from .contract import MES_CONTRACT

D = Decimal

@dataclass(frozen=True)
class PairObservation:
    observed_at: datetime
    spy_price: Decimal
    mes_price: Decimal
    source_spy: str
    source_mes: str
    contract_month: str

    def __post_init__(self) -> None:
        if self.observed_at.tzinfo is None or self.observed_at.utcoffset() is None:
            raise ValueError("observed_at must be timezone-aware")
        if self.spy_price <= 0 or self.mes_price <= 0:
            raise ValueError("paired prices must be positive")
        if not self.source_spy.strip() or not self.source_mes.strip():
            raise ValueError("both observation sources are required")
        if not self.contract_month.strip():
            raise ValueError("MES contract_month is required")

@dataclass(frozen=True)
class TranslationResult:
    observed_at: datetime
    spy_level: Decimal
    spy_price: Decimal
    mes_price: Decimal
    local_scale: Decimal
    mes_level_unrounded: Decimal
    mes_level_tick_aligned: Decimal
    tick_size_points: Decimal
    provenance: dict[str, Any]

def _snap_to_tick(value: Decimal, tick: Decimal) -> Decimal:
    return (value / tick).quantize(D("1"), rounding=ROUND_HALF_UP) * tick

def translate_spy_level(spy_level: Decimal, pair: PairObservation) -> TranslationResult:
    """Map a SPY level using a local ratio from one paired snapshot.

    The caller must ensure source timestamps meet its synchronization policy.
    This function has one paired timestamp and does not invent source-age data.
    """
    if spy_level <= 0:
        raise ValueError("spy_level must be positive")
    scale = pair.mes_price / pair.spy_price
    raw = pair.mes_price + (spy_level - pair.spy_price) * scale
    tick = MES_CONTRACT["tick_size_points"]
    aligned = _snap_to_tick(raw, tick)
    return TranslationResult(
        observed_at=pair.observed_at, spy_level=spy_level,
        spy_price=pair.spy_price, mes_price=pair.mes_price,
        local_scale=scale, mes_level_unrounded=raw,
        mes_level_tick_aligned=aligned, tick_size_points=tick,
        provenance={
            "method": "paired_local_price_ratio_v0.1",
            "source_spy": pair.source_spy, "source_mes": pair.source_mes,
            "contract_month": pair.contract_month,
            "timestamp": pair.observed_at.isoformat(),
            "fixed_10_to_1_assumption": False,
            "execution_authority": False,
        },
    )

def mes_move_value_usd(points: Decimal, contracts: int = 1) -> Decimal:
    """Gross P/L magnitude before commissions, fees, and slippage."""
    if contracts < 1:
        raise ValueError("contracts must be at least one")
    return abs(points) * MES_CONTRACT["point_value_usd"] * contracts

def mes_tick_value_usd(ticks: int, contracts: int = 1) -> Decimal:
    """Gross tick-move magnitude before commissions, fees, and slippage."""
    if contracts < 1:
        raise ValueError("contracts must be at least one")
    return abs(D(ticks)) * MES_CONTRACT["tick_value_usd"] * contracts
