import unittest
from datetime import datetime, timedelta, timezone
from app.mes_reefreq.contracts import ContractWindow, select_mes_contract

class TestContractSchedule(unittest.TestCase):
    def setUp(self):
        self.start = datetime(2026, 12, 1, tzinfo=timezone.utc)
        self.end = datetime(2027, 3, 1, tzinfo=timezone.utc)
        self.window = ContractWindow("MESH27", self.start, self.end, self.end - timedelta(days=1))
    def test_selects_explicit_active_contract(self):
        result = select_mes_contract(self.start + timedelta(days=10), [self.window])
        self.assertTrue(result.accepted)
        self.assertEqual(result.contract_month, "MESH27")
    def test_rejects_schedule_gap(self):
        result = select_mes_contract(self.end + timedelta(days=1), [self.window])
        self.assertFalse(result.accepted)
        self.assertEqual(result.reason, "no_active_contract_window")
    def test_rejects_after_last_trade(self):
        result = select_mes_contract(self.end - timedelta(hours=12), [self.window])
        self.assertFalse(result.accepted)
        self.assertEqual(result.reason, "contract_past_last_trade")
    def test_rejects_overlapping_windows(self):
        second = ContractWindow("MESM27", self.end - timedelta(days=5), self.end + timedelta(days=90), self.end + timedelta(days=89))
        with self.assertRaises(ValueError):
            select_mes_contract(self.end - timedelta(days=1), [self.window, second])
    def test_rejects_naive_selection_time(self):
        with self.assertRaises(ValueError):
            select_mes_contract(datetime(2026, 12, 2), [self.window])

if __name__ == "__main__":
    unittest.main()
