import unittest

from app.mes_reefreq.provider import (
    DatasetDescriptor, DatabentoAdapter, Entitlement, EntitlementState,
    ProviderRequest, SymbolResolution,
)


class FakeGateway:
    def __init__(self, *, datasets=None, resolutions=None, entitlement=None):
        self.datasets = datasets if datasets is not None else [DatasetDescriptor("GLBX.MDP3"), DatasetDescriptor("XNAS.ITCH")]
        self.resolutions = resolutions or [
            SymbolResolution("MES.c.0", "MESM7", "success", "MES"),
            SymbolResolution("SPY", "SPY", "success", "SPY"),
        ]
        self.entitlement = entitlement or Entitlement(
            "GLBX.MDP3", "trades", ("MES.c.0", "SPY"), EntitlementState.VERIFIED, "entitlement-receipt-1"
        )

    def list_datasets(self):
        return self.datasets

    def resolve_symbols(self, dataset, symbols):
        return self.resolutions

    def check_entitlement(self, request):
        return self.entitlement


class TestDatabentoPreflight(unittest.TestCase):
    def setUp(self):
        self.request = ProviderRequest("GLBX.MDP3", "trades", ("MES.c.0", "SPY"), "2026-01-01", "2026-02-01")

    def test_verified_metadata_and_entitlement_is_ready(self):
        result = DatabentoAdapter(FakeGateway()).preflight(self.request)
        self.assertTrue(result.ready)
        self.assertEqual(result.provider, "databento")
        self.assertEqual(result.blockers, ())

    def test_unknown_entitlement_fails_closed(self):
        gateway = FakeGateway(entitlement=Entitlement(
            "GLBX.MDP3", "trades", ("MES.c.0", "SPY"), EntitlementState.UNKNOWN, "pending"
        ))
        result = DatabentoAdapter(gateway).preflight(self.request)
        self.assertFalse(result.ready)
        self.assertTrue(any("entitlement is unknown" in item for item in result.blockers))

    def test_missing_dataset_fails_closed(self):
        result = DatabentoAdapter(FakeGateway(datasets=[])).preflight(self.request)
        self.assertFalse(result.ready)
        self.assertTrue(any("not present" in item for item in result.blockers))

    def test_unresolved_symbol_fails_closed(self):
        gateway = FakeGateway(resolutions=[SymbolResolution("MES.c.0", None, "ambiguous", "MES")])
        result = DatabentoAdapter(gateway).preflight(self.request)
        self.assertFalse(result.ready)
        self.assertTrue(any("SPY" in item for item in result.blockers))

    def test_mismatched_entitlement_scope_fails_closed(self):
        gateway = FakeGateway(entitlement=Entitlement(
            "GLBX.MDP3", "mbp-10", ("MES.c.0",), EntitlementState.VERIFIED, "receipt"
        ))
        result = DatabentoAdapter(gateway).preflight(self.request)
        self.assertFalse(result.ready)
        self.assertGreaterEqual(len(result.blockers), 2)

    def test_requires_explicit_dataset_schema_symbols_and_range(self):
        adapter = DatabentoAdapter(FakeGateway())
        with self.assertRaises(ValueError):
            adapter.preflight(ProviderRequest("", "trades", ("MES.c.0",), "a", "b"))
        with self.assertRaises(ValueError):
            adapter.preflight(ProviderRequest("GLBX.MDP3", "trades", (), "a", "b"))
        with self.assertRaises(ValueError):
            adapter.preflight(ProviderRequest("GLBX.MDP3", "trades", ("MES.c.0",), "b", "a"))


if __name__ == "__main__":
    unittest.main()
