"""Normalize GOLDMICRO trade autopsies into the OURSELF TradingCase envelope.

This adapter is deliberately observational: it does not create a trade signal,
proposal, order, or execution instruction. Broker execution truth and the
GC=F reconstruction reference remain separate market objects.
"""
from __future__ import annotations

from copy import deepcopy
from typing import Any

CONTRACT = "OURSELF.TRADINGCASE.v0.1"


def normalize_goldmicro_autopsy(autopsy: dict[str, Any]) -> dict[str, Any]:
    """Return a loss-preserving, non-authoritative TradingCase envelope.

    The input follows GOLDMICRO_TRADE_AUTOPSY.v0.1. Unknown fields are retained
    under source_payload so a newer autopsy schema cannot silently lose evidence.
    """
    source = deepcopy(autopsy)
    trade = source.get("trade") or {}
    context = source.get("context") or {}
    micro = source.get("microstructure") or {}
    timing = source.get("timing") or {}
    forward = source.get("forward_excursion") or {}
    counterfactual = source.get("counterfactual") or {}
    diagnosis = source.get("diagnosis") or {}
    classification = source.get("classification") or {}
    metadata = source.get("metadata") or {}

    return {
        "contract": CONTRACT,
        "case_type": "RECONSTRUCTION",
        "case_status": "RECORDED",
        "node": {
            "node_code": "GOLDSELFSCAN",
            "reality_code": "GOLDMICRO",
            "source_schema": "GOLDMICRO_TRADE_AUTOPSY.v0.1",
        },
        "instrument_identity": {
            "execution_truth": {
                "source": trade.get("source"),
                "symbol": trade.get("broker_symbol"),
                "direction": trade.get("direction"),
                "entry_timestamp": trade.get("entry_timestamp"),
                "entry_price": trade.get("entry_price"),
                "exit_timestamp": trade.get("exit_timestamp"),
                "exit_price": trade.get("exit_price"),
                "realized_result": trade.get("realized_result"),
            },
            "reference_truth": {
                "symbol": trade.get("reference_symbol") or "GC=F",
                "role": "STANDARDIZED_RECONSTRUCTION_REFERENCE",
            },
            "objects_are_equivalent": False,
        },
        "temporal_context": {
            "h4": deepcopy(context.get("h4")),
            "h1": deepcopy(context.get("h1")),
            "m15": deepcopy(context.get("m15")),
            "m5": deepcopy(micro.get("m5")),
            "m1": deepcopy(micro.get("m1")),
            "forward_excursion": deepcopy(forward),
            "timing": deepcopy(timing),
        },
        "reconstruction": {
            "diagnosis": deepcopy(diagnosis),
            "classification": deepcopy(classification),
            "counterfactual": deepcopy(counterfactual),
            "counterfactual_is_hypothetical": True,
            "threshold_declared_before_outcome_review": bool(
                metadata.get("threshold_declared_before_outcome_review", False)
            ),
        },
        "evidence": {
            "evidence_refs": deepcopy(metadata.get("evidence_refs") or []),
            "analyst": metadata.get("analyst"),
            "created_at": metadata.get("created_at"),
            "source_payload": source,
        },
        "decision": {
            "route": "INSUFFICIENT_EVIDENCE",
            "action": "ABSTAIN",
            "reason": "A trade autopsy is retrospective reconstruction, not a forward trade recommendation.",
        },
        "authority": {
            "execution_authority": "NONE",
            "may_create_order": False,
            "may_modify_order": False,
            "may_claim_live_edge": False,
        },
    }
