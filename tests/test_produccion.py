"""Capa de producción (ficha VBP): c = CI = VBP − VAB en base anual 2024."""
import unittest

from python import produccion
from python.marxian_metrics import bloque_anual_cgi, decompose_cgi_imo_quarterly


class TestProduccionAnual(unittest.TestCase):
    def setUp(self):
        self.p = produccion.produccion_anual(2024)

    def test_valores_2024(self):
        # INDEC sh_VBP_VAB_09_26.xls, Cuadros 2 y 4, millones de pesos corrientes
        self.assertAlmostEqual(self.p["VBP"], 969_282_513.16, places=1)
        self.assertAlmostEqual(self.p["VAB"], 490_113_480.79, places=1)
        self.assertAlmostEqual(self.p["CI"], self.p["VBP"] - self.p["VAB"], places=6)

    def test_vab_total_es_promedio_de_trimestres_anualizados(self):
        q = self.p["VAB_trimestres_anualizados"]
        self.assertAlmostEqual(sum(q) / 4, self.p["VAB"], places=3)

    def test_rotulo_y_estado(self):
        self.assertIn("anual 2024", self.p["rotulo"])
        self.assertEqual(self.p["estado"], "provisorio")

    def test_solo_2024_habilitado(self):
        # Regla 5 / ficha VBP: otros años requieren otra decisión (Q9)
        with self.assertRaises(produccion.ProduccionNoDisponible):
            produccion.produccion_anual(2023)


def _ts(vab_q, year=2024):
    return {f"{year}-Q{i}": {"VAB_pb": v, "RTA": v * 0.43, "EBE": v * 0.41, "IMB": v * 0.17, "OTROS_IMP": -v * 0.01}
            for i, v in enumerate(vab_q, 1)}


class TestBloqueAnual(unittest.TestCase):
    PROD = {"VBP": 2000.0, "VAB": 1000.0, "CI": 1000.0, "estado": "provisorio",
            "fuente": "test", "rotulo": produccion.ROTULO}

    def test_c_es_ci_y_v_s_son_promedios(self):
        b = bloque_anual_cgi(_ts([800, 1000, 1100, 1100]), 0.5, prod=self.PROD)
        self.assertTrue(b["disponible"])
        self.assertEqual(b["c"], 1000.0)
        self.assertAlmostEqual(b["v"], 1000 * (0.43 + 0.5 * 0.17), places=6)
        self.assertAlmostEqual(b["s"], 1000 * (0.41 + 0.5 * 0.17), places=6)

    def test_vab_distinto_entre_fuentes_no_mezcla(self):
        b = bloque_anual_cgi(_ts([900, 900, 900, 900]), 0.5, prod=self.PROD)
        self.assertFalse(b["disponible"])
        self.assertIn("no coincide", b["motivo"])

    def test_falta_un_trimestre(self):
        ts = _ts([1000, 1000, 1000, 1000]); ts.pop("2024-Q4")
        self.assertFalse(bloque_anual_cgi(ts, 0.5, prod=self.PROD)["disponible"])

    def test_variable_faltante_no_entra_como_cero(self):
        # Regla 3 del Hito A: OTROS_IMP ausente en un trimestre -> no disponible, nunca 0
        ts = _ts([1000, 1000, 1000, 1000])
        del ts["2024-Q3"]["OTROS_IMP"]
        b = bloque_anual_cgi(ts, 0.5, prod=self.PROD)
        self.assertFalse(b["disponible"])
        self.assertEqual(b["faltantes"], [{"variable": "OTROS_IMP", "trimestre": "2024-Q3"}])

    def test_variable_none_no_entra_como_cero(self):
        ts = _ts([1000, 1000, 1000, 1000])
        ts["2024-Q1"]["EBE"] = None
        self.assertFalse(bloque_anual_cgi(ts, 0.5, prod=self.PROD)["disponible"])

    def test_trimestral_no_calcula_c(self):
        rows = decompose_cgi_imo_quarterly(_ts([1000, 1000, 1000, 1000]), 0.5)
        self.assertTrue(all(r["c"] is None and r["c_v"] is None and r["p_prime"] is None for r in rows))
        self.assertTrue(all(r["s_v"] is not None for r in rows))


if __name__ == "__main__":
    unittest.main()
