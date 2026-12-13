import unittest
from datetime import datetime, timedelta, timezone
from decimal import Decimal as D
from app.mes_reefreq.synchronization import SourceTimestampPair, evaluate_synchronization
from app.mes_reefreq.events import EventKind, StructuralObservation, assess_structural_sequence

class TestSynchronization(unittest.TestCase):
    def test_within_tolerance(self):
        t = datetime(2026, 12, 12, tzinfo=timezone.utc)
        result = evaluate_synchronization(SourceTimestampPair(t, t + timedelta(milliseconds=50), D("100")))
        self.assertTrue(result.accepted)
        self.assertEqual(result.skew_ms, D("50.0"))
    def test_skew_rejected(self):
        t = datetime(2026, 12, 12, tzinfo=timezone.utc)
        result = evaluate_synchronization(SourceTimestampPair(t, t + timedelta(milliseconds=101), D("100")))
        self.assertFalse(result.accepted)
        self.assertEqual(result.reason, "source_timestamp_skew_exceeded")
    def test_naive_time_rejected(self):
        t = datetime(2026, 12, 12)
        with self.assertRaises(ValueError):
            evaluate_synchronization(SourceTimestampPair(t, t, D("100")))

class TestStructuralEvents(unittest.TestCase):
    def obs(self, second, kind, direction=None):
        return StructuralObservation(datetime(2026, 12, 12, tzinfo=timezone.utc) + timedelta(seconds=second), kind, D("6000"), D("6000"), "fixture", f"e{second}", direction)
    def test_full_sequence_is_observed_not_signal(self):
        kinds = [EventKind.TOUCH, EventKind.BREAK, EventKind.ACCEPTANCE, EventKind.WALL_WEAKENING, EventKind.CORRIDOR_OPEN, EventKind.DISPLACEMENT]
        items = [self.obs(i, kind, "up" if kind in (EventKind.BREAK, EventKind.ACCEPTANCE, EventKind.DISPLACEMENT) else None) for i, kind in enumerate(kinds)]
        result = assess_structural_sequence(items)
        self.assertEqual(result.status, "structurally_observed")
        self.assertEqual(result.direction, "up")
    def test_incomplete_sequence_does_not_promote(self):
        result = assess_structural_sequence([self.obs(0, EventKind.TOUCH)])
        self.assertEqual(result.status, "incomplete")
        self.assertIn("displacement", result.missing_events)
    def test_contradictory_direction_fails_closed(self):
        result = assess_structural_sequence([self.obs(0, EventKind.BREAK, "up"), self.obs(1, EventKind.DISPLACEMENT, "down")])
        self.assertEqual(result.status, "contradictory")
    def test_requires_direction_for_break(self):
        with self.assertRaises(ValueError):
            self.obs(0, EventKind.BREAK)

if __name__ == "__main__":
    unittest.main()
