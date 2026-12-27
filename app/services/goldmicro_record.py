"""Build deterministic, loss-preserving GOLDMICRO persistence records."""
from __future__ import annotations

import hashlib
import json
from copy import deepcopy
from typing import Any

from app.services.goldmicro_adapter import normalize_goldmicro_autopsy


REQUIRED_TRADE_FIELDS = (
    "trade_id",
    "source",
    "broker_symbol",
    "direction",
    "entry_timestamp",
    "entry_price",
    "exit_timestamp",
    "exit_price",
)


def build_goldmicro_record(autopsy: dict[str, Any]) -> dict[str, Any]:
    """Validate identity fields and produce a stable content-addressed record.

    This function performs no database writes and creates no trading authority.
    """
    if not isinstance(autopsy, dict):
        raise ValueError("autopsy must be an object")
    trade = autopsy.get("trade")
    if not isinstance(trade, dict):
        raise ValueError("trade object is required")

    missing = [
        field for field in REQUIRED_TRADE_FIELDS
        if trade.get(field) is None or str(trade.get(field)).strip() == ""
    ]
    if missing:
        raise ValueError("missing required trade fields: " + ", ".join(missing))

    direction = str(trade["direction"]).upper()
    if direction not in {"LONG", "SHORT"}:
        raise ValueError("direction must be LONG or SHORT")

    source_payload = deepcopy(autopsy)
    canonical = json.dumps(
        source_payload,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
        default=str,
    ).encode("utf-8")
    digest = hashlib.sha256(canonical).hexdigest()

    trading_case = normalize_goldmicro_autopsy(source_payload)
    return {
        "source": str(trade["source"]),
        "source_trade_id": str(trade["trade_id"]),
        "broker_symbol": str(trade["broker_symbol"]),
        "reference_symbol": str(trade.get("reference_symbol") or "GC=F"),
        "direction": direction,
        "payload_sha256": digest,
        "source_payload": source_payload,
        "trading_case": trading_case,
    }
