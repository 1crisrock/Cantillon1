"""Escala de las participaciones CGI (series 53.1): fracción → porcentaje."""
import unittest

from python.indec_ingester import _is_pct_variable, normalize_observations


class TestPctScale(unittest.TestCase):
    def setUp(self):
        raw = {
            "53.1_EBE_0_0_27": [("2024-Q1", 0.3712)],
            "53.1_TRTA_0_0_37": [("2024-Q1", 0.4655)],
        }
        self.docs = {d["variable"]: d for d in normalize_observations(raw)}

    def test_detecta_variables_pct(self):
        for v in ("RTA_PCT", "EBE_PCT", "OTROS_IMP_PCT"):
            self.assertTrue(_is_pct_variable(v))
        for v in ("VAB", "RTA", "EBE", "IMO_JOBS"):
            self.assertFalse(_is_pct_variable(v))

    def test_fraccion_se_guarda_como_porcentaje(self):
        self.assertAlmostEqual(self.docs["EBE_PCT"]["value"], 37.12)
        self.assertAlmostEqual(self.docs["RTA_PCT"]["value"], 46.55)

    def test_unidad_percent(self):
        self.assertEqual(self.docs["EBE_PCT"]["unit"], "percent")


if __name__ == "__main__":
    unittest.main()
