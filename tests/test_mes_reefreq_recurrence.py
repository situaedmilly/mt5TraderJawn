import unittest
from datetime import datetime, timedelta, timezone
from decimal import Decimal as D
from app.mes_reefreq.recurrence import RecurrenceObservation, analyze_recurrence

class TestRecurrence(unittest.TestCase):
    def item(self, second, *, direction="up", session="RTH-2026-12-12", outcome="target_first", contract="MESH27"):
        return RecurrenceObservation("MES", "touch-break-acceptance", datetime(2026, 12, 12, tzinfo=timezone.utc) + timedelta(seconds=second), session, contract, direction, outcome, D("20"), D("8"), D("22"), D("3"), "index_points", f"ev-{second}-{direction}")
    def test_detects_cluster_using_explicit_window_and_minimum(self):
        result = analyze_recurrence([self.item(0), self.item(8), self.item(16)], analysis_window_seconds=D("20"), min_occurrences=3)
        self.assertEqual(len(result), 1)
        self.assertTrue(result[0].recurrent)
        self.assertEqual(result[0].qualifying_window_occurrences, 3)
        self.assertEqual(result[0].target_first_count, 3)
    def test_does_not_promote_sparse_events(self):
        result = analyze_recurrence([self.item(0), self.item(60), self.item(120)], analysis_window_seconds=D("20"), min_occurrences=3)
        self.assertFalse(result[0].recurrent)
        self.assertEqual(result[0].qualifying_window_occurrences, 1)
    def test_does_not_mix_direction_or_contract_month(self):
        items = [self.item(0), self.item(1, direction="down"), self.item(2, contract="MESM27")]
        result = analyze_recurrence(items, analysis_window_seconds=D("20"), min_occurrences=2)
        self.assertEqual(len(result), 3)
        self.assertTrue(all(not x.recurrent for x in result))
    def test_rejects_mes_without_contract_month(self):
        item = self.item(0, contract=None)
        with self.assertRaises(ValueError):
            item.__post_init__()
    def test_rejects_mixed_units(self):
        with self.assertRaises(ValueError):
            RecurrenceObservation("MES", "x", datetime(2026, 12, 12, tzinfo=timezone.utc), "RTH", "MESH27", "up", "unresolved", D("20"), D("8"), D("1"), D("1"), "USD", "e1")

if __name__ == "__main__":
    unittest.main()
