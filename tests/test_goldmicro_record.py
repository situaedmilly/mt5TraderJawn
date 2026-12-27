import pytest

from app.services.goldmicro_record import build_goldmicro_record


def payload():
    return {
        "trade": {
            "trade_id": "BROKER-100",
            "source": "broker_export",
            "instrument": "XAUUSD",
            "broker_symbol": "XAUUSD.a",
            "reference_symbol": "GC=F",
            "direction": "long",
            "entry_timestamp": "2026-12-01T14:30:00Z",
            "entry_price": "4200.10",
            "exit_timestamp": "2026-12-01T14:45:00Z",
            "exit_price": "4203.10",
            "realized_result": "3.00",
        },
        "metadata": {"evidence_refs": ["evidence://BROKER-100"]},
    }


def test_record_is_deterministic_and_preserves_both_market_objects():
    original = payload()
    first = build_goldmicro_record(original)
    second = build_goldmicro_record(original)
    assert first["payload_sha256"] == second["payload_sha256"]
    assert first["broker_symbol"] == "XAUUSD.a"
    assert first["reference_symbol"] == "GC=F"
    assert first["trading_case"]["authority"]["execution_authority"] == "NONE"
    assert first["source_payload"] == original


def test_missing_identity_fields_fail_closed():
    original = payload()
    del original["trade"]["broker_symbol"]
    with pytest.raises(ValueError, match="broker_symbol"):
        build_goldmicro_record(original)


def test_invalid_direction_fails_closed():
    original = payload()
    original["trade"]["direction"] = "FLAT"
    with pytest.raises(ValueError, match="direction"):
        build_goldmicro_record(original)
