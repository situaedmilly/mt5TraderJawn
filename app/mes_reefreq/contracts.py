"""Explicit MES contract schedule selection; never guesses a front month."""
from dataclasses import dataclass
from datetime import datetime

@dataclass(frozen=True)
class ContractWindow:
    contract_month: str
    effective_from: datetime
    effective_until: datetime
    last_trade_at: datetime

    def __post_init__(self) -> None:
        if not self.contract_month.strip():
            raise ValueError("contract_month is required")
        for label, value in (("effective_from", self.effective_from), ("effective_until", self.effective_until), ("last_trade_at", self.last_trade_at)):
            if value.tzinfo is None or value.utcoffset() is None:
                raise ValueError(f"{label} must be timezone-aware")
        if not self.effective_from < self.effective_until:
            raise ValueError("effective window must be non-empty")
        if not self.effective_from < self.last_trade_at < self.effective_until:
            raise ValueError("last_trade_at must fall inside the effective window")

@dataclass(frozen=True)
class ContractSelection:
    accepted: bool
    contract_month: str | None
    reason: str

def select_mes_contract(at: datetime, schedule: list[ContractWindow]) -> ContractSelection:
    """Select only when exactly one exchange-sourced window is active.

    Schedule data must be sourced from authoritative contract reference data.
    Gaps and overlaps fail closed; there is no synthetic quarterly inference.
    """
    if at.tzinfo is None or at.utcoffset() is None:
        raise ValueError("selection timestamp must be timezone-aware")
    for left, right in zip(sorted(schedule, key=lambda x: x.effective_from), sorted(schedule, key=lambda x: x.effective_from)[1:]):
        if left.effective_until > right.effective_from:
            raise ValueError("contract schedule contains overlapping windows")
    matches = [item for item in schedule if item.effective_from <= at < item.effective_until]
    if len(matches) == 0:
        return ContractSelection(False, None, "no_active_contract_window")
    if len(matches) > 1:
        return ContractSelection(False, None, "ambiguous_active_contract")
    selected = matches[0]
    if at >= selected.last_trade_at:
        return ContractSelection(False, None, "contract_past_last_trade")
    return ContractSelection(True, selected.contract_month, "selected")
