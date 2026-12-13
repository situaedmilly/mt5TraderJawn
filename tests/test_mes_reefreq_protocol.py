import unittest
from datetime import datetime, timezone
from decimal import Decimal

from app.mes_reefreq.protocol import ProtocolParameter, ResearchProtocol


class TestResearchProtocol(unittest.TestCase):
    def make_protocol(self, **overrides):
        values = dict(
            protocol_id="MES-REEFREQ-RESEARCH-001",
            version="0.1.0",
            instrument="MES",
            event_signature="TOUCH_BREAK_ACCEPTANCE",
            parameters=(
                ProtocolParameter("wall_mutation_threshold", Decimal("1.25"), "ratio"),
                ProtocolParameter("minimum_displacement", Decimal("4"), "MES_points"),
            ),
            recurrence_window_seconds=900,
            minimum_occurrences=5,
            target_distance=Decimal("8"),
            adverse_distance=Decimal("4"),
            outcome_window_seconds=1800,
            outcome_unit="MES_points",
            session_scope="RTH",
            valid_from=datetime(2026, 1, 1, tzinfo=timezone.utc),
            valid_until=datetime(2027, 1, 1, tzinfo=timezone.utc),
            source_reference="founder-approved-research-spec",
        )
        values.update(overrides)
        return ResearchProtocol(**values)

    def test_protocol_digest_is_stable_and_parameter_order_independent(self):
        a = self.make_protocol()
        b = self.make_protocol(parameters=tuple(reversed(a.parameters)))
        self.assertEqual(a.protocol_digest, b.protocol_digest)
        self.assertEqual(len(a.protocol_digest), 64)

    def test_parameter_change_changes_digest(self):
        a = self.make_protocol()
        b = self.make_protocol(target_distance=Decimal("9"))
        self.assertNotEqual(a.protocol_digest, b.protocol_digest)

    def test_protocol_applies_only_inside_explicit_validity_window(self):
        protocol = self.make_protocol()
        self.assertTrue(protocol.applies_at(datetime(2026, 6, 1, tzinfo=timezone.utc)))
        self.assertFalse(protocol.applies_at(datetime(2027, 1, 1, tzinfo=timezone.utc)))

    def test_rejects_missing_parameter_set(self):
        with self.assertRaisesRegex(ValueError, "at least one"):
            self.make_protocol(parameters=())

    def test_rejects_duplicate_parameter_names(self):
        p = ProtocolParameter("wall", Decimal("1"), "ratio")
        with self.assertRaisesRegex(ValueError, "unique"):
            self.make_protocol(parameters=(p, p))

    def test_rejects_zero_recurrence_window_or_minimum(self):
        with self.assertRaises(ValueError):
            self.make_protocol(recurrence_window_seconds=0)
        with self.assertRaises(ValueError):
            self.make_protocol(minimum_occurrences=1)

    def test_rejects_naive_or_reversed_validity(self):
        with self.assertRaisesRegex(ValueError, "timezone-aware"):
            self.make_protocol(valid_from=datetime(2026, 1, 1))
        with self.assertRaisesRegex(ValueError, "after"):
            self.make_protocol(valid_until=datetime(2025, 1, 1, tzinfo=timezone.utc))

    def test_rejects_non_positive_thresholds(self):
        with self.assertRaises(ValueError):
            ProtocolParameter("wall", Decimal("0"), "ratio")
        with self.assertRaisesRegex(ValueError, "target_distance"):
            self.make_protocol(target_distance=Decimal("-1"))


if __name__ == "__main__":
    unittest.main()
