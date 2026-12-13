import unittest
from datetime import datetime, timedelta, timezone
from decimal import Decimal as D
from app.mes_reefreq.marketdata import Instrument, MarketEventType, MarketDataRecord, validate_market_batch

class TestMarketDataContract(unittest.TestCase):
    def record(self, *, lag_ms=5, event_id="x", kind=MarketEventType.TRADE, instrument=Instrument.MES):
        t = datetime(2026, 12, 12, tzinfo=timezone.utc)
        return MarketDataRecord(instrument, kind, t, t + timedelta(milliseconds=lag_ms), "fixture", event_id, "RTH", "MESH27" if instrument == Instrument.MES else None, price=D("6000"), size=D("1"))
    def test_accepts_valid_mes_trade(self):
        result = validate_market_batch([self.record()], max_delivery_lag_ms=D("10"))
        self.assertEqual(len(result), 1)
    def test_rejects_duplicate_source_event(self):
        with self.assertRaises(ValueError):
            validate_market_batch([self.record(), self.record()], max_delivery_lag_ms=D("10"))
    def test_rejects_delivery_lag(self):
        with self.assertRaises(ValueError):
            validate_market_batch([self.record(lag_ms=11)], max_delivery_lag_ms=D("10"))
    def test_rejects_mes_without_contract_month(self):
        t = datetime(2026, 12, 12, tzinfo=timezone.utc)
        with self.assertRaises(ValueError):
            MarketDataRecord(Instrument.MES, MarketEventType.TRADE, t, t, "fixture", "x", "RTH", None, price=D("6000"), size=D("1"))
    def test_rejects_crossed_quote(self):
        t = datetime(2026, 12, 12, tzinfo=timezone.utc)
        with self.assertRaises(ValueError):
            MarketDataRecord(Instrument.SPY, MarketEventType.QUOTE, t, t, "fixture", "q1", "RTH", bid=D("601"), ask=D("600"))

if __name__ == "__main__":
    unittest.main()
