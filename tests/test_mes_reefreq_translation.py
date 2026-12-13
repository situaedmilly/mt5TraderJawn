import unittest
from datetime import datetime, timedelta, timezone
from decimal import Decimal as D
from app.mes_reefreq import MES_CONTRACT, PairObservation, translate_spy_level
from app.mes_reefreq.translation import translate_spy_displacement
from app.mes_reefreq.translation import mes_move_value_usd, mes_tick_value_usd

class TestMESContract(unittest.TestCase):
    def test_contract_economics(self):
        self.assertEqual(MES_CONTRACT["multiplier"], D("5"))
        self.assertEqual(MES_CONTRACT["tick_size_points"], D("0.25"))
        self.assertEqual(MES_CONTRACT["tick_value_usd"], D("1.25"))
        self.assertEqual(MES_CONTRACT["point_value_usd"], D("5"))

    def test_point_and_tick_value(self):
        self.assertEqual(mes_move_value_usd(D("1")), D("5"))
        self.assertEqual(mes_tick_value_usd(1), D("1.25"))
        self.assertEqual(mes_move_value_usd(D("2"), 3), D("30"))

    def pair(self):
        return PairObservation(datetime(2026, 12, 12, 15, 0, tzinfo=timezone.utc), datetime(2026, 12, 12, 15, 0, tzinfo=timezone.utc), D("100"), D("600"), D("6050"), "fixture", "fixture", "MESH27")

    def test_translation_uses_local_ratio_and_tick_alignment(self):
        result = translate_spy_level(D("602"), self.pair())
        self.assertEqual(result.local_scale, D("6050") / D("600"))
        self.assertEqual(result.mes_level_tick_aligned % D("0.25"), D("0"))
        self.assertFalse(result.provenance["fixed_10_to_1_assumption"])
        self.assertFalse(result.provenance["execution_authority"])

    def test_two_dollar_spy_hypothesis_maps_with_observed_local_scale(self):
        result = translate_spy_displacement(D("2"), self.pair())
        self.assertEqual(result.mes_displacement_unrounded, D("2") * (D("6050") / D("600")))
        self.assertEqual(result.mes_displacement_tick_aligned % D("0.25"), D("0"))
        self.assertFalse(result.provenance["is_prediction"])

    def test_rejects_zero_displacement(self):
        with self.assertRaises(ValueError):
            translate_spy_displacement(D("0"), self.pair())

    def test_rejects_naive_timestamp(self):
        with self.assertRaises(ValueError):
            PairObservation(datetime(2026, 12, 12, 15, 0), datetime(2026, 12, 12, 15, 0), D("100"), D("600"), D("6050"), "fixture", "fixture", "MESH27")

    def test_rejects_missing_source(self):
        with self.assertRaises(ValueError):
            PairObservation(datetime(2026, 12, 12, 15, 0, tzinfo=timezone.utc), datetime(2026, 12, 12, 15, 0, tzinfo=timezone.utc), D("100"), D("600"), D("6050"), "", "fixture", "MESH27")

    def test_rejects_pair_outside_timestamp_tolerance(self):
        t = datetime(2026, 12, 12, 15, 0, tzinfo=timezone.utc)
        with self.assertRaises(ValueError):
            PairObservation(t, t + timedelta(milliseconds=101), D("100"), D("600"), D("6050"), "fixture", "fixture", "MESH27")

    def test_rejects_non_positive_level(self):
        with self.assertRaises(ValueError):
            translate_spy_level(D("0"), self.pair())

if __name__ == "__main__":
    unittest.main()
