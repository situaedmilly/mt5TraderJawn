"""Synchronized paired-observation SPY-to-MES level translation."""
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP
from typing import Any
from .contract import MES_CONTRACT
from .synchronization import SourceTimestampPair, evaluate_synchronization

D = Decimal

@dataclass(frozen=True)
class PairObservation:
    spy_observed_at: datetime
    mes_observed_at: datetime
    max_skew_ms: Decimal
    spy_price: Decimal
    mes_price: Decimal
    source_spy: str
    source_mes: str
    contract_month: str

    def __post_init__(self) -> None:
        sync = evaluate_synchronization(SourceTimestampPair(
            self.spy_observed_at, self.mes_observed_at, self.max_skew_ms
        ))
        if not sync.accepted:
            raise ValueError(f"SPY/MES pair rejected: {sync.reason}; skew_ms={sync.skew_ms}")
        if self.spy_price <= 0 or self.mes_price <= 0:
            raise ValueError("paired prices must be positive")
        if not self.source_spy.strip() or not self.source_mes.strip():
            raise ValueError("both observation sources are required")
        if not self.contract_month.strip():
            raise ValueError("MES contract_month is required")

    @property
    def observed_at(self) -> datetime:
        return max(self.spy_observed_at, self.mes_observed_at)

@dataclass(frozen=True)
class DisplacementTranslation:
    spy_displacement_usd: Decimal
    mes_displacement_unrounded: Decimal
    mes_displacement_tick_aligned: Decimal
    local_scale: Decimal
    tick_size_points: Decimal
    provenance: dict[str, Any]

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
    """Map a SPY level using a synchronized local paired-price ratio.

    PairObservation rejects naive timestamps and source skew beyond the
    caller-supplied tolerance before translation can occur.
    """
    if spy_level <= 0:
        raise ValueError("spy_level must be positive")
    scale = pair.mes_price / pair.spy_price
    raw = pair.mes_price + (spy_level - pair.spy_price) * scale
    tick = MES_CONTRACT["tick_size_points"]
    aligned = _snap_to_tick(raw, tick)
    skew = abs((pair.spy_observed_at - pair.mes_observed_at).total_seconds()) * 1000
    return TranslationResult(
        observed_at=pair.observed_at, spy_level=spy_level,
        spy_price=pair.spy_price, mes_price=pair.mes_price,
        local_scale=scale, mes_level_unrounded=raw,
        mes_level_tick_aligned=aligned, tick_size_points=tick,
        provenance={
            "method": "synchronized_paired_local_ratio_v0.1",
            "source_spy": pair.source_spy, "source_mes": pair.source_mes,
            "spy_timestamp": pair.spy_observed_at.isoformat(),
            "mes_timestamp": pair.mes_observed_at.isoformat(),
            "observed_timestamp_skew_ms": str(skew),
            "max_allowed_skew_ms": str(pair.max_skew_ms),
            "contract_month": pair.contract_month,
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


def translate_spy_displacement(spy_displacement_usd: Decimal, pair: PairObservation) -> DisplacementTranslation:
    """Translate an explicit SPY displacement hypothesis into MES points.

    The caller supplies the SPY displacement; no fixed $2 or 10:1 target is
    embedded. This is a local measurement transform, not a predicted move.
    """
    if spy_displacement_usd <= 0:
        raise ValueError("spy_displacement_usd must be positive")
    scale = pair.mes_price / pair.spy_price
    raw = spy_displacement_usd * scale
    tick = MES_CONTRACT["tick_size_points"]
    aligned = _snap_to_tick(raw, tick)
    return DisplacementTranslation(
        spy_displacement_usd, raw, aligned, scale, tick,
        {
            "method": "synchronized_paired_local_ratio_v0.1",
            "source_spy": pair.source_spy, "source_mes": pair.source_mes,
            "spy_timestamp": pair.spy_observed_at.isoformat(),
            "mes_timestamp": pair.mes_observed_at.isoformat(),
            "contract_month": pair.contract_month,
            "is_prediction": False,
            "execution_authority": False,
        },
    )
