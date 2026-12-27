"""IMD-47 (regla 14): App B lee la CGI del archivo congelado, el mismo que audita el Backtesting."""
import copy
import urllib.request

import pytest

from python import data_loader, indec_ingester
from python.cuenta import cgi, contrato, fuentes
from scripts import audit_2024q1 as audit


@pytest.fixture(autouse=True)
def _sin_cache():
    cgi.totales_trimestrales.cache_clear()
    yield
    cgi.totales_trimestrales.cache_clear()


def test_t19_app_b_no_descarga_y_coincide_con_el_backtesting(monkeypatch):
    def sin_red(*a, **k):
        raise AssertionError("la CGI no se descarga: se lee de data/congelado")
    monkeypatch.setattr(indec_ingester, "fetch_all_series", sin_red)
    monkeypatch.setattr(urllib.request, "urlopen", sin_red)
    ts = data_loader.DataSource(prefer_api=False).cgi_imo_ts("milei")
    assert "2024-Q1" in ts and len(ts) == 10
    fila = audit.run_audit("2024-Q1")["metrics"]           # nivel 4: Chequeos usa el motor (C8) y da el mismo valor
    for var, k in {"VAB_pb": "vab", "RTA": "rta", "IMB": "imb", "OTROS_IMP": "otros_imp", "EBE": "ebe"}.items():
        assert ts["2024-Q1"][var] == pytest.approx(fila[k], abs=0.01), var


def test_t19b_hash_distinto_corta(monkeypatch):
    c = copy.deepcopy(contrato.cargar())
    c["fuentes"]["cgi_imo"]["sha256"] = "0" * 64
    monkeypatch.setattr(contrato, "cargar", lambda *a, **k: c)
    with pytest.raises(fuentes.FuenteError):
        cgi.totales_trimestrales()


def test_t19c_celda_vacia_no_se_completa():
    cols = ["indice_tiempo"] + list(cgi.COLUMNAS_TOTAL.values())
    texto = ",".join(cols) + "\n" + "2024-01-01,100,40,,-3,43\n"
    fila = cgi.parsear(texto)["2024-Q1"]
    assert "IMB" not in fila                               # regla 3: nunca 0
    assert fila["RTA"] == 40.0


def test_t19d_cou_congelado_sin_descarga_y_sin_ceros(monkeypatch, tmp_path):
    """IMD-47: el COU de la App C se lee de data/congelado (SHA-256 del manifiesto) y la primera
    lectura tiene la misma forma que las siguientes (antes, claves int → departamentos en 0)."""
    from python import cou_ingester

    def sin_red(*a, **k):
        raise AssertionError("el COU no se descarga")
    monkeypatch.setattr(urllib.request, "urlopen", sin_red)
    monkeypatch.setattr(cou_ingester, "CACHE_DIR", tmp_path)        # sin caché previa
    # Producción no tiene restos de descargas viejas en /tmp (así falló en Cloud Run el 21-dic)
    import tempfile
    monkeypatch.setattr(tempfile, "gettempdir", lambda: str(tmp_path / "tmp_vacio"))
    primera = cou_ingester.download_and_parse_cou(2018)
    segunda = cou_ingester.download_and_parse_cou(2018)
    assert primera == segunda
    assert set(primera["dept_value_added"]["dept_vab"]) == {"1", "2", "3"}
