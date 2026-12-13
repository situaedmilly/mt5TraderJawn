import unittest
from datetime import datetime, timedelta, timezone
from decimal import Decimal as D
from app.mes_reefreq.outcomes import PriceSample, evaluate_first_passage

class TestFirstPassage(unittest.TestCase):
    def samples(self, prices):
        start = datetime(2026, 12, 12, tzinfo=timezone.utc)
        return [PriceSample(start + timedelta(seconds=i), D(str(p)), "fixture", f"s{i}") for i, p in enumerate(prices)]
    def test_target_first_up(self):
        result = evaluate_first_passage(self.samples([100, 100.5, 101, 102, 103]), baseline=D("100"), direction="up", target_distance=D("2"), adverse_distance=D("1"))
        self.assertEqual(result.outcome, "target_first")
        self.assertEqual(result.first_passage_evidence_id, "s3")
        self.assertEqual(result.samples_examined, 5)
        self.assertEqual(result.max_favorable_excursion, D("3"))
    def test_adverse_first_down_direction(self):
        result = evaluate_first_passage(self.samples([100, 99.5, 101]), baseline=D("100"), direction="down", target_distance=D("2"), adverse_distance=D("1"))
        self.assertEqual(result.outcome, "adverse_first")
        self.assertEqual(result.first_passage_evidence_id, "s2")
    def test_unresolved_retains_mfe_mae(self):
        result = evaluate_first_passage(self.samples([100, 101, 99.5]), baseline=D("100"), direction="up", target_distance=D("2"), adverse_distance=D("2"))
        self.assertEqual(result.outcome, "unresolved")
        self.assertEqual(result.max_favorable_excursion, D("1"))
        self.assertEqual(result.max_adverse_excursion, D("0.5"))
        self.assertEqual(result.samples_examined, 3)
    def test_rejects_non_chronological_samples(self):
        items = self.samples([100, 101])
        items.reverse()
        with self.assertRaises(ValueError):
            evaluate_first_passage(items, baseline=D("100"), direction="up", target_distance=D("2"), adverse_distance=D("1"))
    def test_requires_explicit_positive_thresholds(self):
        with self.assertRaises(ValueError):
            evaluate_first_passage(self.samples([100]), baseline=D("100"), direction="up", target_distance=D("0"), adverse_distance=D("1"))

if __name__ == "__main__":
    unittest.main()
