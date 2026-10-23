"""Línea base de python/reproduction_metrics.py (T11, T12, T13).

T11: nombre desconocido en department_of -> Dept III (H9). Se invertirá en C10.
T12: cou_enhanced_value_category usa split 0.6/0.4 (H7). Se invertirá en C10.
T13: excepción al cargar COU deja cou_available False (H10). Invertido en C2.3: el error queda en warnings.
"""
import json

import pytest

from python import reproduction_metrics as rm
from python import data_loader


def test_t11_department_of_desconocido_va_a_dept_iii():
    """H9: nombre de flujo inexistente -> Dept III (valor 3)."""
    assert rm.department_of("Nombre Inexistente XYZ", "source") == 3
    assert rm.department_of("Otro Nombre Raro", "destination") == 3


def test_t12_cou_enhanced_value_category_split_60_40():
    """H7: v = 0.6*VAB, s = 0.4*VAB (provisional)."""
    cou = {
        "dept_value_added": {
            "dept_intermediate": {"1": 100.0, "2": 50.0, "3": 10.0},
            "dept_vab": {"1": 200.0, "2": 80.0, "3": 30.0},
        },
        "dept_flow_matrix": {"matrix": {}},
    }
    res = rm.cou_enhanced_value_category({}, cou)
    # Dept I
    assert res[1]["v"] == pytest.approx(120.0)
    assert res[1]["s"] == pytest.approx(80.0)
    assert res[1]["c"] == pytest.approx(100.0)
    assert res[1]["vab"] == pytest.approx(200.0)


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
