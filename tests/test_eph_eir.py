"""EIR: códigos de la EPH según el diseño de registro del INDEC."""
import unittest

import pandas as pd

from python.eph_processor import EPHProcessor


def _proc(rows):
    p = EPHProcessor.__new__(EPHProcessor)
    cols = ["CH06", "ESTADO", "CAT_OCUP", "PP07H", "INTENSI", "PP10A", "PP02E", "PONDERA"]
    p.df = pd.DataFrame(rows, columns=cols)
    p.clean_and_prepare_variables()
    return p.calculate_eir()


class TestEIR(unittest.TestCase):
    def test_ocupado_pleno_registrado_no_es_eir(self):
        # INTENSI 2 = ocupado pleno; PP07H 1 = con descuento jubilatorio
        r = _proc([[30, 1, 3, 1, 2, 0, 0, 100]])
        self.assertEqual(r["EIR_Total_poblacion"], 0)

    def test_subocupado_es_flotante(self):
        r = _proc([[30, 1, 3, 1, 1, 0, 0, 100]])
        self.assertEqual(r["Desglose_EIR"]["Flotante_poblacion"], 100)

    def test_desocupado_mas_de_un_anio_es_estancado(self):
        # PP10A 5 = «más de 1 año» buscando
        r = _proc([[40, 2, 0, 0, 0, 5, 0, 100], [40, 2, 0, 0, 0, 2, 5, 50]])
        self.assertEqual(r["Desglose_EIR"]["Estancado_poblacion"], 100)

    def test_desocupado_de_un_anio_o_menos_es_flotante(self):
        # Ficha Q15: PP10A 1–4 (hasta 1 año buscando) -> población flotante
        r = _proc([[40, 2, 0, 0, 0, 4, 0, 100], [40, 2, 0, 0, 0, 5, 0, 30]])
        self.assertEqual(r["Desglose_EIR"]["Flotante_poblacion"], 100)
        self.assertEqual(r["Desglose_EIR"]["Estancado_poblacion"], 30)

    def test_desocupado_sin_duracion_queda_fuera_y_se_informa(self):
        r = _proc([[40, 2, 0, 0, 0, 9, 0, 80]])
        self.assertEqual(r["EIR_Total_poblacion"], 0)
        self.assertEqual(r["Desocupados_sin_duracion_poblacion"], 80)

    def test_inactivo_desalentado_es_latente(self):
        # PP02E 3 = «se cansó de buscar trabajo»; 5 = otras razones (no cuenta)
        r = _proc([[40, 3, 0, 0, 0, 0, 3, 100], [40, 3, 0, 0, 0, 0, 5, 70]])
        self.assertEqual(r["Desglose_EIR"]["Latente_poblacion"], 100)


if __name__ == "__main__":
    unittest.main()


class TestCacheCongelado(unittest.TestCase):
    def test_fallback_congelado_version_2(self):
        import pathlib
        from python import eph_processor as e
        old = e.CACHE_DIR
        try:
            e.CACHE_DIR = pathlib.Path("/tmp/__sin_cache_eph__")
            d = e.load_or_process(None)
        finally:
            e.CACHE_DIR = old
        self.assertEqual(d.get("method_version"), e.EIR_METHOD_VERSION)
        # Método v3 (ficha Q15): antes 34,14 %; los desocupados de un año o menos suman ≈ 5,6 p.p.
        self.assertAlmostEqual(d["quarters"]["2024-Q2"]["EIR_sobre_PEA_pct"], 39.72, places=2)
