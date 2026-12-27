from app.core.identity import OperatorPrincipal, get_current_principal
from app.main import app


def sample_payload():
    return {
        "trade": {
            "trade_id": "GM-0001",
            "source": "goldmicro-import-v1",
            "broker_symbol": "XAUUSD",
            "reference_symbol": "GC=F",
            "direction": "LONG",
            "entry_timestamp": "2026-12-01T14:30:00Z",
            "entry_price": "4200.10",
            "exit_timestamp": "2026-12-01T14:45:00Z",
            "exit_price": "4204.10",
        },
        "analysis": {"note": "retrospective reconstruction only"},
    }


def principal():
    return OperatorPrincipal(
        subject="founder-001",
        role="founder",
        capabilities=frozenset({"goldmicro:write", "goldmicro:read"}),
        issuer="https://identity.example.test",
    )


def test_goldmicro_intake_is_idempotent_and_preserves_source(client):
    app.dependency_overrides[get_current_principal] = principal
    payload = sample_payload()
    first = client.post("/goldmicro/autopsies", json=payload)
    second = client.post("/goldmicro/autopsies", json=payload)

    assert first.status_code == 201
    assert second.status_code == 200
    assert first.json()["id"] == second.json()["id"]
    assert first.json()["payload_sha256"] == second.json()["payload_sha256"]
    assert first.json()["source_payload"] == payload
    assert first.json()["ingested_by_subject"] == "founder-001"
    assert first.json()["ingested_by_issuer"] == "https://identity.example.test"


def test_goldmicro_conflicting_identity_is_rejected_without_overwrite(client):
    app.dependency_overrides[get_current_principal] = principal
    original = sample_payload()
    changed = sample_payload()
    changed["trade"]["exit_price"] = "4190.00"

    first = client.post("/goldmicro/autopsies", json=original)
    conflict = client.post("/goldmicro/autopsies", json=changed)
    listing = client.get("/goldmicro/autopsies")

    assert first.status_code == 201
    assert conflict.status_code == 409
    assert len(listing.json()) == 1
    assert listing.json()[0]["source_payload"] == original


def test_goldmicro_listing_requires_read_capability(client):
    app.dependency_overrides[get_current_principal] = lambda: OperatorPrincipal(
        subject="reader-001",
        role="viewer",
        capabilities=frozenset(),
        issuer="https://identity.example.test",
    )
    response = client.get("/goldmicro/autopsies")
    assert response.status_code == 403
