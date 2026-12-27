from decimal import Decimal

import pytest

from app.services.risk_engine import (
    InstrumentRiskSpec,
    calculate_bounded_position_size,
)


def spec():
    return InstrumentRiskSpec(
        tick_size=Decimal("0.01"),
        tick_value_per_lot=Decimal("1.00"),
        quote_to_account_fx=Decimal("1.00"),
        lot_step=Decimal("0.01"),
        minimum_lot=Decimal("0.01"),
        maximum_lot=Decimal("100.00"),
        fees_per_lot_round_trip=Decimal("2.00"),
        slippage_ticks=Decimal("2"),
    )


def test_position_size_is_bounded_by_declared_risk():
    result = calculate_bounded_position_size(
        account_equity=Decimal("10000"),
        risk_fraction=Decimal("0.01"),
        entry_price=Decimal("100"),
        stop_price=Decimal("99"),
        spec=spec(),
    )
    assert result["quantity"] > 0
    assert result["estimated_max_loss"] <= result["risk_budget"]


def test_quantity_rounds_down_to_venue_step():
    result = calculate_bounded_position_size(
        account_equity=Decimal("1000"),
        risk_fraction=Decimal("0.01"),
        entry_price=Decimal("100"),
        stop_price=Decimal("99"),
        spec=spec(),
    )
    assert result["quantity"] % Decimal("0.01") == 0


@pytest.mark.parametrize("fraction", [Decimal("0"), Decimal("1"), Decimal("1.5")])
def test_invalid_risk_fraction_fails_closed(fraction):
    with pytest.raises(ValueError):
        calculate_bounded_position_size(
            account_equity=Decimal("10000"),
            risk_fraction=fraction,
            entry_price=Decimal("100"),
            stop_price=Decimal("99"),
            spec=spec(),
        )


def test_missing_or_invalid_contract_economics_fails_closed():
    bad = InstrumentRiskSpec(
        tick_size=Decimal("0"),
        tick_value_per_lot=Decimal("1"),
        quote_to_account_fx=Decimal("1"),
        lot_step=Decimal("0.01"),
        minimum_lot=Decimal("0.01"),
        maximum_lot=Decimal("10"),
    )
    with pytest.raises(ValueError):
        calculate_bounded_position_size(
            account_equity=Decimal("10000"),
            risk_fraction=Decimal("0.01"),
            entry_price=Decimal("100"),
            stop_price=Decimal("99"),
            spec=bad,
        )


def test_below_minimum_returns_zero_not_forced_minimum():
    constrained = InstrumentRiskSpec(
        tick_size=Decimal("0.01"),
        tick_value_per_lot=Decimal("1000"),
        quote_to_account_fx=Decimal("1"),
        lot_step=Decimal("0.01"),
        minimum_lot=Decimal("0.01"),
        maximum_lot=Decimal("10"),
    )
    result = calculate_bounded_position_size(
        account_equity=Decimal("100"),
        risk_fraction=Decimal("0.01"),
        entry_price=Decimal("100"),
        stop_price=Decimal("99"),
        spec=constrained,
    )
    assert result["quantity"] == 0
    assert result["sizing_status"] == "BELOW_VENUE_MINIMUM"
