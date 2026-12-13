"""Append-only, hash-chained JSONL journal for unmodified provider event payloads."""
import hashlib
import json
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any


GENESIS_HASH = "0" * 64


@dataclass(frozen=True)
class JournalReceipt:
    sequence: int
    source: str
    event_id: str
    previous_hash: str
    record_hash: str


def _canonical(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


class RawEventJournal:
    """Durable append-only journal. Duplicate source/event IDs fail closed."""

    def __init__(self, path: str | Path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def append(self, *, source: str, event_id: str, received_at: str, payload: dict[str, Any]) -> JournalReceipt:
        if not source.strip() or not event_id.strip() or not received_at.strip():
            raise ValueError("source, event_id, and received_at are required")
        if not isinstance(payload, dict):
            raise ValueError("raw payload must be a JSON object")
        self.verify()
        previous_hash = GENESIS_HASH
        sequence = 1
        seen: set[tuple[str, str]] = set()
        if self.path.exists():
            with self.path.open("r", encoding="utf-8") as stream:
                for line in stream:
                    entry = json.loads(line)
                    seen.add((entry["source"], entry["event_id"]))
                    previous_hash = entry["record_hash"]
                    sequence += 1
        if (source, event_id) in seen:
            raise ValueError(f"duplicate raw event: {source}/{event_id}")
        body = {
            "sequence": sequence,
            "source": source,
            "event_id": event_id,
            "received_at": received_at,
            "payload": payload,
            "previous_hash": previous_hash,
        }
        record_hash = hashlib.sha256(_canonical(body)).hexdigest()
        entry = {**body, "record_hash": record_hash}
        encoded = _canonical(entry) + b"\n"
        fd = os.open(self.path, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
        try:
            with os.fdopen(fd, "ab", closefd=True) as stream:
                stream.write(encoded)
                stream.flush()
                os.fsync(stream.fileno())
        except Exception:
            raise
        return JournalReceipt(sequence, source, event_id, previous_hash, record_hash)

    def verify(self) -> tuple[JournalReceipt, ...]:
        if not self.path.exists():
            return ()
        receipts: list[JournalReceipt] = []
        previous_hash = GENESIS_HASH
        seen: set[tuple[str, str]] = set()
        with self.path.open("r", encoding="utf-8") as stream:
            for expected_sequence, line in enumerate(stream, start=1):
                try:
                    entry = json.loads(line)
                    source, event_id = entry["source"], entry["event_id"]
                    if (source, event_id) in seen:
                        raise ValueError("duplicate source event ID")
                    if entry["sequence"] != expected_sequence:
                        raise ValueError("journal sequence discontinuity")
                    if entry["previous_hash"] != previous_hash:
                        raise ValueError("journal previous-hash mismatch")
                    body = {key: entry[key] for key in (
                        "sequence", "source", "event_id", "received_at", "payload", "previous_hash"
                    )}
                    actual_hash = hashlib.sha256(_canonical(body)).hexdigest()
                    if entry["record_hash"] != actual_hash:
                        raise ValueError("journal record hash mismatch")
                except (KeyError, TypeError, json.JSONDecodeError) as exc:
                    raise ValueError(f"invalid journal entry at sequence {expected_sequence}") from exc
                seen.add((source, event_id))
                previous_hash = actual_hash
                receipts.append(JournalReceipt(expected_sequence, source, event_id, body["previous_hash"], actual_hash))
        return tuple(receipts)
