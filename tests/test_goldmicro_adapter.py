from app.services.goldmicro_adapter import CONTRACT, normalize_goldmicro_autopsy


def sample_autopsy():
    return {
        "trade": {
            "trade_id": "T-001",
            "source": "broker_export",
            "instrument": "XAUUSD",
            "broker_symbol": "XAUUSD.a",
            "reference_symbol": "GC=F",
            "direction": "LONG",
            "entry_timestamp": "2026-12-01T14:30:00Z",
            "entry_price": "4200.10",
            "exit_timestamp": "2026-12-01T14:45:00Z",
            "exit_price": "4203.10",
            "realized_result": "3.00",
        },
        "context": {"h4": {"structure": "range"}},
        "microstructure": {
            "m5": {"state_at_entry": "ACTIVE"},
            "m1": {"admission_state": "VALID"},
        },
        "forward_excursion": {"+5m": {"mfe": "2.0", "mae": "0.5"}},
        "timing": {"admission": "VALID"},
        "counterfactual": {"first_valid_admission": "2026-12-01T14:29:00Z"},
        "diagnosis": {"admission": "VALID"},
        "classification": {"primary_failure": None},
        "metadata": {
            "analyst": "human",
            "evidence_refs": ["evidence://trade/T-001"],
            "threshold_declared_before_outcome_review": True,
        },
    }


def test_broker_and_reference_symbols_remain_distinct():
    result = normalize_goldmicro_autopsy(sample_autopsy())
    identity = result["instrument_identity"]
    assert identity["execution_truth"]["symbol"] == "XAUUSD.a"
    assert identity["reference_truth"]["symbol"] == "GC=F"
    assert identity["objects_are_equivalent"] is False


def test_autopsy_never_becomes_execution_authority():
    result = normalize_goldmicro_autopsy(sample_autopsy())
    assert result["decision"]["route"] == "INSUFFICIENT_EVIDENCE"
    assert result["decision"]["action"] == "ABSTAIN"
    assert result["authority"]["execution_authority"] == "NONE"
    assert result["authority"]["may_create_order"] is False


def test_source_payload_is_preserved_without_mutating_input():
    original = sample_autopsy()
    result = normalize_goldmicro_autopsy(original)
    assert result["contract"] == CONTRACT
    assert result["evidence"]["source_payload"] == original
    assert original["trade"]["broker_symbol"] == "XAUUSD.a"


def test_missing_threshold_is_explicitly_false():
    original = sample_autopsy()
    del original["metadata"]["threshold_declared_before_outcome_review"]
    result = normalize_goldmicro_autopsy(original)
    assert result["reconstruction"]["threshold_declared_before_outcome_review"] is False
