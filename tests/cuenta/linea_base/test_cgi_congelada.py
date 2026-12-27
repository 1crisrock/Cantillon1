"""IMD-47 (regla 14): App B lee la CGI del archivo congelado, el mismo que audita el Backtesting."""
import copy
import urllib.request
from dataclasses import replace

import pytest

from python import data_loader, indec_ingester, marxian_metrics
from python.cuenta import contrato, convencional, fuentes, motor
from scripts import audit_2024q1 as audit


def test_t19_app_b_no_descarga_y_coincide_con_el_backtesting(monkeypatch):
    def sin_red(*a, **k):
        raise AssertionError("la CGI no se descarga: se lee de data/congelado")
    monkeypatch.setattr(indec_ingester, "fetch_all_series", sin_red)
    monkeypatch.setattr(urllib.request, "urlopen", sin_red)
    ts = data_loader.DataSource(prefer_api=False).cgi_imo_ts("milei")
    assert "2024-Q1" in ts and len(ts) == 10


def test_nivel_4_la_misma_cuenta_en_las_dos_pantallas():
    """Criterio de aceptación: Chequeos y Cuentas marxistas coinciden en los indicadores compartidos, en los 42 trimestres."""
    conv = marxian_metrics.compute_all("all", ds=data_loader.DataSource(prefer_api=False))["convencional"]
    assert conv["trimestres"] == 42 and (conv["trimestral"][0]["q"], conv["trimestral"][-1]["q"]) == ("2016-Q1", "2026-Q2")
    for fila in conv["trimestral"]:
        m = audit.run_audit(fila["q"])["metrics"]
        assert [fila[k] for k in ("vab", "rta", "imb", "oins", "ebe")] == [m[k] for k in ("vab", "rta", "imb", "otros_imp", "ebe")], fila["q"]
        assert fila["participacion_salarial"] == pytest.approx(m["participacion_salarial"], abs=5.1e-5), fila["q"]


def test_consumo_intermedio_2024_sale_del_motor():
    """Ficha VBP: CI = VBP − VAB, anual 2024, y solo si el período trae los cuatro trimestres."""
    v = convencional.trimestre("2024-T1").valores
    ds = data_loader.DataSource(prefer_api=False)
    assert marxian_metrics.compute_all("milei", ds=ds)["convencional"]["ci_referencia_2024"] == round(float(v["VBP"][None].monto - v["VAB_P"][None].monto), 2)
    assert marxian_metrics.compute_all("macri", ds=ds)["convencional"]["ci_referencia_2024"] is None


def test_t19b_hash_distinto_corta(monkeypatch):
    c = copy.deepcopy(contrato.cargar())
    c["fuentes"]["cgi_imo"]["sha256"] = "0" * 64
    monkeypatch.setattr(contrato, "cargar", lambda *a, **k: c)
    with pytest.raises(fuentes.FuenteError):
        data_loader.DataSource(prefer_api=False).cgi_imo_ts("milei")


def test_t19c_un_dato_que_falta_no_se_completa(monkeypatch):
    real = convencional.trimestre("2024-T1")
    vacio = motor.Valor(None, "millones_ars", "anualizado", motor.Estado.NO_DISPONIBLE, "x@1", None, "vacío")
    rota = replace(real, valores={**real.valores, "IMB": {**real.valores["IMB"], None: vacio}})
    monkeypatch.setattr(convencional, "trimestre", lambda p: rota)
    fila = convencional.serie(["2024-Q1"])["2024-Q1"]
    assert "IMB" not in fila and fila["RTA"] > 0           # regla 3: nunca 0


def test_t19e_si_un_control_falla_no_hay_serie(monkeypatch):
    real = convencional.trimestre("2024-T1")
    malo = replace(real.controles["carga_cgi"], ok=False)
    monkeypatch.setattr(convencional, "trimestre", lambda p: replace(real, controles={**real.controles, "carga_cgi": malo}))
    with pytest.raises(ValueError, match="carga_cgi"):
        convencional.serie(["2024-Q1"])
    assert convencional.serie(["2015-Q4"]) == {}            # fuera de la fuente: no aparece, no se inventa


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
