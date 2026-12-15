"""App C: los flujos fiscales se muestran como redistribución, no como c/v/s."""
import unittest

from python import reproduction_metrics as rm
from python.payloads import build_app_c


class _FakeDS:
    warnings: list = []  # interfaz de DataSource desde C2.3

    def fiscal_flows(self, period, mode):
        return {
            "unit": "T ARS",
            "sources": [{"name": "IVA (VAT)", "value": 10.0}, {"name": "Export Duties", "value": 2.0}],
            "destinations": [{"name": "ANSES (Pensions)", "value": 9.0}, {"name": "Debt Interest", "value": 3.0}],
            "links": [{"source": "IVA (VAT)", "target": "ANSES (Pensions)", "value": 9.0},
                      {"source": "IVA (VAT)", "target": "Debt Interest", "value": 1.0},
                      {"source": "Export Duties", "target": "Debt Interest", "value": 2.0}],
        }

    def cou_matrix(self, year):
        return {"dept_flow_matrix": {"matrix": {1: {1: 1e9}}}, "dept_value_added": {}, "final_demand_totals": {}}


class TestFiscalBasis(unittest.TestCase):
    def setUp(self):
        self.r = rm.compute_all("milei", ds=_FakeDS())

    def test_no_reproduction_on_fiscal_flows(self):
        self.assertEqual(self.r["basis"], rm.FISCAL_BASIS)
        self.assertFalse(self.r["reproduction_valid"])
        for k in ("value_category_matrix", "simple_reproduction", "expanded_reproduction"):
            self.assertIsNone(self.r[k])

    def test_cou_no_se_mezcla_con_flujos_fiscales(self):
        # Antes se sumaban 1e9 (miles de $ 2018) a una matriz en T ARS
        self.assertEqual(self.r["departmental_flow_matrix"]["row_totals"][2], 10.0)
        self.assertEqual(self.r["departmental_flow_matrix"]["row_totals"][1], 2.0)

    def test_sin_categorias_cvs_en_pipeline(self):
        self.assertTrue(all(e["source_kind"] is None for e in self.r["pipeline"]["edges"]))

    def test_payload_sin_balances(self):
        keys = {k["key"] for k in build_app_c("milei", "nominal", self.r)["kpis"]}
        self.assertNotIn("balance_ii", keys)
        self.assertIn("reproduction_status", keys)


if __name__ == "__main__":
    unittest.main()
