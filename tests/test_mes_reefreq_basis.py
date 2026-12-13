import unittest
from datetime import datetime, timedelta, timezone
from decimal import Decimal as D
from app.mes_reefreq.basis import BasisObservation, measure_mes_basis

class TestMESBasis(unittest.TestCase):
    def item(self, session_mes="RTH", delta_ms=10):
        t = datetime(2026, 12, 12, 15, 0, tzinfo=timezone.utc)
        return BasisObservation(t, t + timedelta(milliseconds=delta_ms), D("6000"), D("6001.25"), "MESH27", "cash-index-fixture", "mes-fixture", "RTH", session_mes, D("50"))
    def test_measures_basis_in_index_points(self):
        result = measure_mes_basis(self.item())
        self.assertTrue(result.accepted)
        self.assertEqual(result.basis_index_points, D("1.25"))
    def test_rejects_session_mismatch(self):
        result = measure_mes_basis(self.item(session_mes="ETH"))
        self.assertFalse(result.accepted)
        self.assertEqual(result.reason, "session_mismatch")
        self.assertIsNone(result.basis_index_points)
    def test_rejects_timestamp_skew(self):
        result = measure_mes_basis(self.item(delta_ms=51))
        self.assertFalse(result.accepted)
        self.assertEqual(result.reason, "source_timestamp_skew_exceeded")
    def test_requires_contract_and_sources(self):
        item = self.item()
        bad = BasisObservation(item.observed_at_index, item.observed_at_mes, item.cash_index_level, item.mes_price, "", item.index_source, item.mes_source, item.session_id_index, item.session_id_mes, item.max_skew_ms)
        with self.assertRaises(ValueError):
            measure_mes_basis(bad)

if __name__ == "__main__":
    unittest.main()
