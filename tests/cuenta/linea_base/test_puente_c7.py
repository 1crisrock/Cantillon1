"""C7 — puente (H22): una sola lista de valores permitidos, errores estructurados, --app cuenta y
estados opcionales en los KPI."""
import json
import re
from pathlib import Path

import pytest

from python import marxian_metrics as mm
from python import payloads, serve

RAIZ = Path(__file__).resolve().parents[3]
ROUTE = RAIZ / "app" / "api" / "python" / "[[...path]]" / "route.js"


def test_t18_una_sola_fuente_de_valores_permitidos():
    puente = json.loads((RAIZ / "python" / "puente_contrato.json").read_text(encoding="utf-8"))
    assert tuple(puente["sources"]) == mm.SOURCES          # el motor y el puente no pueden divergir
    assert "cuenta" in puente["apps"] and "auto" not in puente["sources"]
    assert serve.PUENTE == puente
    js = ROUTE.read_text(encoding="utf-8")
    assert "puente_contrato.json" in js
    # la ruta no vuelve a declarar sus propias listas (validación triplicada, H22)
    assert not re.search(r"const (APPS|PERIODS|MODES|SOURCES) = \[", js)


@pytest.mark.parametrize("argv, fragmento", [
    (["--app", "x"], "--app"),
    (["--source", "auto"], "--source"),
    (["--imb-alpha", "2"], "imb_alpha"),
    (["--accumulation-rate", "-0.1"], "accumulation_rate"),
])
def test_t18b_parametros_invalidos_salen_como_json(capsys, argv, fragmento):
    assert serve.main(argv) == 2
    err = json.loads(capsys.readouterr().out)["error"]
    assert err["tipo"] == "parametros_invalidos" and fragmento in err["mensaje"]


def test_t18c_app_cuenta_no_calcula_nada(capsys):
    assert serve.main(["--app", "cuenta"]) == 0
    doc = json.loads(capsys.readouterr().out)
    p = doc["payload"]
    assert doc["engine"] == "cuenta" and p["periodo"] == "2024-T1"
    assert p["contrato"]["valido"] is True
    assert p["fuentes"] and all(f["ok"] for f in p["fuentes"].values())
    assert all(ind["valor"] is None for ind in p["indicadores"].values())     # regla 2, motor pendiente
    assert p["indicadores"]["tasa_ganancia"]["estado"] == "no_disponible"
    assert p["indicadores"]["participacion_salarial"]["estado"] == "pendiente"
    assert p["motor"] == {"estado": "pendiente", "tarea": "C6"}


def test_t18d_kpi_con_estado():
    k = payloads.kpi("x", "X", None, status="no_disponible", requires="D2")
    assert (k["status"], k["requires"]) == ("no_disponible", "D2")
    assert "status" not in payloads.kpi("y", "Y", 1.0)                         # opcional: no aparece si no se da
    with pytest.raises(ValueError):
        payloads.kpi("z", "Z", 0.0, status="no_disponible")                   # regla 2: nunca un número
    with pytest.raises(ValueError):
        payloads.kpi("z", "Z", None, status="inventado")
