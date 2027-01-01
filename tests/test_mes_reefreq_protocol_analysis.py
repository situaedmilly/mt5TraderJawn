import unittest
from datetime import datetime, timezone
from decimal import Decimal

from app.mes_reefreq.protocol import ProtocolParameter, ResearchProtocol
from app.mes_reefreq.protocol_analysis import analyze_protocol_recurrence
from app.mes_reefreq.recurrence import RecurrenceObservation


class TestProtocolBoundRecurrence(unittest.TestCase):
    def setUp(self):
        self.protocol = ResearchProtocol(
            protocol_id="MES-REEFREQ-TEST",
            version="1.0.0",
            instrument="MES",
            event_signature="TOUCH_BREAK_ACCEPTANCE",
            parameters=(ProtocolParameter("wall_ratio", Decimal("1.2"), "ratio"),),
            recurrence_window_seconds=600,
            minimum_occurrences=2,
            target_distance=Decimal("8"),
            adverse_distance=Decimal("4"),
            outcome_window_seconds=1200,
            outcome_unit="index_points",
            session_scope="RTH",
            valid_from=datetime(2026, 1, 1, tzinfo=timezone.utc),
            valid_until=datetime(2027, 1, 1, tzinfo=timezone.utc),
            source_reference="founder-spec-rev-1",
        )
        self.observations = [
            RecurrenceObservation("MES", "TOUCH_BREAK_ACCEPTANCE",
                datetime(2026, 6, 1, 14, 0, tzinfo=timezone.utc), "MES-2026-06-01-RTH", "MESZ6",
                "up", "target_first", Decimal("8"), Decimal("4"), Decimal("9"),
                Decimal("2"), "index_points", "e-1", "RTH"),
            RecurrenceObservation("MES", "TOUCH_BREAK_ACCEPTANCE",
                datetime(2026, 6, 1, 14, 5, tzinfo=timezone.utc), "MES-2026-06-01-RTH", "MESZ6",
                "up", "adverse_first", Decimal("8"), Decimal("4"), Decimal("3"),
                Decimal("4"), "index_points", "e-2", "RTH"),
        ]

    def test_uses_protocol_window_and_minimum_and_returns_digest(self):
        result = analyze_protocol_recurrence(self.protocol, self.observations)
        self.assertEqual(result.accepted_observations, 2)
        self.assertEqual(result.protocol_digest, self.protocol.protocol_digest)
        self.assertTrue(result.summaries[0].recurrent)

    def test_rejects_mismatched_instrument(self):
        changed = list(self.observations)
        changed[0] = RecurrenceObservation(
            "SPY", "TOUCH_BREAK_ACCEPTANCE", changed[0].observed_at, "MES-2026-06-01-RTH", None,
            "up", "target_first", Decimal("8"), Decimal("4"), Decimal("9"),
            Decimal("2"), "USD", "e-1", "RTH")
        with self.assertRaisesRegex(ValueError, "instrument"):
            analyze_protocol_recurrence(self.protocol, changed)

    def test_rejects_mismatched_event_threshold_and_unit(self):
        for field, value, message in (
            ("event_key", "OTHER", "event signature"),
            ("target_distance", Decimal("9"), "target distance"),
            ("adverse_distance", Decimal("5"), "adverse distance"),
            ("session_scope", "ETH", "session scope"),
        ):
            changed = list(self.observations)
            original = changed[0]
            data = original.__dict__.copy()
            data[field] = value
            changed[0] = RecurrenceObservation(**data)
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, message):
                analyze_protocol_recurrence(self.protocol, changed)

    def test_rejects_protocol_unit_mismatch(self):
        from dataclasses import replace
        mismatched = replace(self.protocol, outcome_unit="USD")
        with self.assertRaisesRegex(ValueError, "distance unit"):
            analyze_protocol_recurrence(mismatched, self.observations)

    def test_rejects_observations_outside_protocol_validity(self):
        changed = list(self.observations)
        original = changed[0]
        data = original.__dict__.copy()
        data["observed_at"] = datetime(2027, 1, 1, tzinfo=timezone.utc)
        changed[0] = RecurrenceObservation(**data)
        with self.assertRaisesRegex(ValueError, "validity window"):
            analyze_protocol_recurrence(self.protocol, changed)


if __name__ == "__main__":
    unittest.main()
