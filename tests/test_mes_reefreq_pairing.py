import unittest
from datetime import datetime, timedelta, timezone
from decimal import Decimal as D
from app.mes_reefreq.marketdata import Instrument, MarketEventType, MarketDataRecord
from app.mes_reefreq.pairing import pair_spy_mes, pair_spx_mes_basis
from app.mes_reefreq.translation import translate_spy_level
from app.mes_reefreq.basis import measure_mes_basis

class TestMarketPairing(unittest.TestCase):
    def setUp(self):
        self.t = datetime(2026, 12, 12, 15, 0, tzinfo=timezone.utc)
        self.spy = MarketDataRecord(Instrument.SPY, MarketEventType.TRADE, self.t, self.t, "feed", "spy-1", "RTH", price=D("600"), size=D("10"))
        self.mes = MarketDataRecord(Instrument.MES, MarketEventType.TRADE, self.t + timedelta(milliseconds=10), self.t + timedelta(milliseconds=10), "feed", "mes-1", "RTH", "MESH27", price=D("6050"), size=D("1"))
        self.spx = MarketDataRecord(Instrument.SPX, MarketEventType.INDEX, self.t, self.t, "feed", "spx-1", "RTH", price=D("6048"))
    def test_spy_mes_pair_flows_into_level_translation(self):
        pair = pair_spy_mes(self.spy, self.mes, max_skew_ms=D("50"))
        result = translate_spy_level(D("602"), pair)
        self.assertEqual(result.provenance["source_spy"], "feed:spy-1")
        self.assertEqual(result.provenance["source_mes"], "feed:mes-1")
    def test_pair_rejects_session_mismatch(self):
        other = MarketDataRecord(Instrument.MES, MarketEventType.TRADE, self.t, self.t, "feed", "mes-2", "ETH", "MESH27", price=D("6050"), size=D("1"))
        with self.assertRaises(ValueError):
            pair_spy_mes(self.spy, other, max_skew_ms=D("50"))
    def test_pair_rejects_skew(self):
        with self.assertRaises(ValueError):
            pair_spy_mes(self.spy, self.mes, max_skew_ms=D("5"))
    def test_spx_mes_basis_pair_flows_into_basis_measurement(self):
        basis = measure_mes_basis(pair_spx_mes_basis(self.spx, self.mes, max_skew_ms=D("50")))
        self.assertTrue(basis.accepted)
        self.assertEqual(basis.basis_index_points, D("2"))

if __name__ == "__main__":
    unittest.main()
