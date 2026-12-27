"""python/reproduction_metrics.py (T11, T12, T13). T11 y T12 invertidos en C10 (H9, H7, H8); T13, en C2.3 (H10)."""
import json

import pytest

from python import reproduction_metrics as rm
from python import data_loader
from python import fiscal_reclasificado as fr


def test_t11_un_flujo_desconocido_es_un_error():
    """H9 (invertido en C10): antes caía en el grupo III sin aviso. Vale para las tres tablas de clasificación."""
    for lado in ("source", "destination"):
        with pytest.raises(fr.FlujoSinClasificar, match="Nombre Raro"):
            rm.department_of("Nombre Raro", lado)
        with pytest.raises(fr.FlujoSinClasificar, match="Nombre Raro"):
            fr.agrupar({"sources": [{"name": "Nombre Raro", "value": 1}], "destinations": [{"name": "Nombre Raro", "value": 1}]}, lado)


@pytest.mark.parametrize("periodo", ["kirchner", "macri", "fernandez", "milei", "all"])
def test_t11b_todos_los_flujos_de_la_app_estan_clasificados(periodo):
    flujos = data_loader.DataSource(prefer_api=False).fiscal_flows(periodo, "nominal")
    for lado, clave in (("source", "sources"), ("destination", "destinations")):
        total = round(sum(x["value"] for x in flujos[clave]), 2)
        assert fr.agrupar(flujos, lado)["total"] == pytest.approx(total)
        assert sum(rm.department_totals(flujos)[clave].values()) == pytest.approx(total, abs=0.05)


def test_t12_sin_60_40_ni_esquemas_sobre_flujos_fiscales():
    """H7 y H8 (invertido en C10): se borró el reparto v = 0,6·VAB y s = 0,4·VAB, y los balances sobre impuestos y gastos."""
    for nombre in ("cou_enhanced_value_category", "value_category_matrix", "simple_reproduction", "expanded_reproduction"):
        assert not hasattr(rm, nombre), nombre


def test_t13_cou_exception_queda_en_warnings():
    """H10 (invertido en C2.3): excepción de COU -> cou_available False, con el error en warnings."""
    class DummyDS(data_loader.DataSource):
        def cou_matrix(self, year=2018):
            raise Exception("boom")

    ds = DummyDS()
    out = rm.compute_all(period="milei", mode="nominal", ds=ds)
    assert out.get("cou_available") is False
    # C2.3b (revisión de Cristian): el error conserva el tipo de excepción
    assert {"fuente": "cou", "error": "Exception: boom"} in out["warnings"]
    # El error viaja en warnings, no en claves sueltas
    assert "cou_error" not in out
    assert "error" not in out
    assert "boom" in json.dumps(out, default=str)
