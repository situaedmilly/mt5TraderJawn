import json
import tempfile
import unittest
from pathlib import Path

from app.mes_reefreq.raw_journal import RawEventJournal


class TestRawEventJournal(unittest.TestCase):
    def test_append_verifies_hash_chain_and_preserves_payload(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "raw.jsonl"
            journal = RawEventJournal(path)
            payload = {"symbol": "MESM7", "price": "6123.25", "vendor": {"sequence": 9}}
            first = journal.append(source="databento", event_id="evt-1", received_at="2026-01-01T00:00:00Z", payload=payload)
            second = journal.append(source="databento", event_id="evt-2", received_at="2026-01-01T00:00:01Z", payload={"price": "6123.50"})
            receipts = journal.verify()
            self.assertEqual(len(receipts), 2)
            self.assertEqual(second.previous_hash, first.record_hash)
            entries = [json.loads(line) for line in path.read_text().splitlines()]
            self.assertEqual(entries[0]["payload"], payload)
            self.assertEqual(path.stat().st_mode & 0o777, 0o600)

    def test_duplicate_event_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            journal = RawEventJournal(Path(directory) / "raw.jsonl")
            journal.append(source="feed", event_id="same", received_at="t1", payload={})
            with self.assertRaisesRegex(ValueError, "duplicate"):
                journal.append(source="feed", event_id="same", received_at="t2", payload={})

    def test_tampering_is_detected_before_next_append(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "raw.jsonl"
            journal = RawEventJournal(path)
            journal.append(source="feed", event_id="one", received_at="t1", payload={"p": "1"})
            entry = json.loads(path.read_text())
            entry["payload"]["p"] = "999"
            path.write_text(json.dumps(entry) + "\n")
            with self.assertRaisesRegex(ValueError, "hash mismatch"):
                journal.append(source="feed", event_id="two", received_at="t2", payload={})

    def test_rejects_missing_identity(self):
        with tempfile.TemporaryDirectory() as directory:
            journal = RawEventJournal(Path(directory) / "raw.jsonl")
            with self.assertRaises(ValueError):
                journal.append(source="", event_id="id", received_at="t", payload={})


if __name__ == "__main__":
    unittest.main()
