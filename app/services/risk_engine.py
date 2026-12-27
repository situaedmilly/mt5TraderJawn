"""Instrument-aware, fail-closed position sizing.

No instrument defaults are inferred. Callers must supply contract economics,
conversion rate, friction assumptions, and venue quantity constraints.
"""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, ROUND_FLOOR


@dataclass(frozen=True)
class InstrumentRiskSpec:
    tick_size: Decimal
    tick_value_per_lot: Decimal
    quote_to_account_fx: Decimal
    lot_step: Decimal
    minimum_lot: Decimal
    maximum_lot: Decimal
    fees_per_lot_round_trip: Decimal = Decimal("0")
    slippage_ticks: Decimal = Decimal("0")


def calculate_bounded_position_size(
    *,
    account_equity: Decimal,
    risk_fraction: Decimal,
    entry_price: Decimal,
    stop_price: Decimal,
    spec: InstrumentRiskSpec,
) -> dict[str, Decimal | str]:
    """Calculate quantity rounded down to venue lot step.

    Risk per lot includes stop distance, declared slippage, quote-to-account
    conversion, and round-trip fees. Invalid or incomplete economics fail closed.
    """
    values = (
        account_equity,
        risk_fraction,
        entry_price,
        stop_price,
        spec.tick_size,
        spec.tick_value_per_lot,
        spec.quote_to_account_fx,
        spec.lot_step,
        spec.minimum_lot,
        spec.maximum_lot,
        spec.fees_per_lot_round_trip,
        spec.slippage_ticks,
    )
    if any(value is None for value in values):
        raise ValueError("All capital, price, and instrument specification fields are required")
    if account_equity <= 0:
        raise ValueError("account_equity must be positive")
    if not (Decimal("0") < risk_fraction < Decimal("1")):
        raise ValueError("risk_fraction must be greater than 0 and less than 1")
    if entry_price <= 0 or stop_price <= 0 or entry_price == stop_price:
        raise ValueError("entry and stop must be positive and distinct")
    if spec.tick_size <= 0 or spec.tick_value_per_lot <= 0:
        raise ValueError("tick_size and tick_value_per_lot must be positive")
    if spec.quote_to_account_fx <= 0 or spec.lot_step <= 0:
        raise ValueError("conversion rate and lot_step must be positive")
    if spec.minimum_lot < 0 or spec.maximum_lot <= 0:
        raise ValueError("invalid venue quantity bounds")
    if spec.minimum_lot > spec.maximum_lot:
        raise ValueError("minimum_lot cannot exceed maximum_lot")
    if spec.fees_per_lot_round_trip < 0 or spec.slippage_ticks < 0:
        raise ValueError("fees and slippage cannot be negative")

    stop_ticks = abs(entry_price - stop_price) / spec.tick_size
    loss_per_lot = (
        (stop_ticks + spec.slippage_ticks)
        * spec.tick_value_per_lot
        * spec.quote_to_account_fx
        + spec.fees_per_lot_round_trip
    )
    if loss_per_lot <= 0:
        raise ValueError("calculated loss per lot must be positive")

    risk_budget = account_equity * risk_fraction
    raw_quantity = risk_budget / loss_per_lot
    bounded_quantity = min(raw_quantity, spec.maximum_lot)
    steps = (bounded_quantity / spec.lot_step).to_integral_value(rounding=ROUND_FLOOR)
    quantity = steps * spec.lot_step

    if quantity < spec.minimum_lot:
        quantity = Decimal("0")

    estimated_max_loss = quantity * loss_per_lot
    return {
        "quantity": quantity,
        "risk_budget": risk_budget,
        "estimated_max_loss": estimated_max_loss,
        "loss_per_lot": loss_per_lot,
        "unrounded_quantity": raw_quantity,
        "sizing_status": "SIZED" if quantity > 0 else "BELOW_VENUE_MINIMUM",
    }
