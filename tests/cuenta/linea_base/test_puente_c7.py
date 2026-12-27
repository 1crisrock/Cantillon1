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
    (["--real-term", "101"], "real_term"),
    (["--imb-alpha", "0.5"], "--imb-alpha"),                       # retirados en C10
    (["--accumulation-rate", "0.5"], "--accumulation-rate"),
])
def test_t18b_parametros_invalidos_salen_como_json(capsys, argv, fragmento):
    assert serve.main(argv) == 2
    err = json.loads(capsys.readouterr().out)["error"]
    assert err["tipo"] == "parametros_invalidos" and fragmento in err["mensaje"]


def test_t18c_app_cuenta_trae_los_valores_del_motor(capsys):
    """Invertido (IMD-7, ficha VAL): el motor está validado y conectado. Las categorías marxistas siguen sin valor."""
    assert serve.main(["--app", "cuenta"]) == 0
    doc = json.loads(capsys.readouterr().out)
    p = doc["payload"]
    assert doc["engine"] == "cuenta" and p["periodo"] == "2024-T1"
    assert p["contrato"]["valido"] is True
    assert p["fuentes"] and all(f["ok"] for f in p["fuentes"].values())
    marxistas = ("capital_constante_consumido", "capital_variable", "plusvalia", "tasa_explotacion", "composicion_capital", "tasa_ganancia")
    for n in marxistas:                                                        # regla 2
        assert (p["indicadores"][n]["valor"], p["indicadores"][n]["estado"]) == (None, "no_disponible"), n
    assert p["indicadores"]["participacion_salarial"]["estado"] == "ok"
    assert p["indicadores"]["participacion_laboral_ajustada"]["estado"] == "parcial"          # ficha Q8
    assert p["motor"]["estado"] == "validado" and p["motor"]["periodo"] == p["participacion"]["periodo"] == "2024-T1"


def test_t18c2_si_el_motor_no_publica_no_hay_valores(capsys, monkeypatch):
    def falla():
        raise ValueError("no se publica: fallan los controles agregacion")
    monkeypatch.setattr(serve.cuenta_convencional, "publicar", falla)
    assert serve.main(["--app", "cuenta"]) == 0
    doc = json.loads(capsys.readouterr().out)
    p = doc["payload"]
    assert p["participacion"] is None and all(i["valor"] is None for i in p["indicadores"].values())
    assert p["motor"]["estado"] == "bloqueado" and "agregacion" in doc["warnings"][0]["error"]     # el motivo no se oculta


def test_t18d_kpi_con_estado():
    k = payloads.kpi("x", "X", None, status="no_disponible", requires="D2")
    assert (k["status"], k["requires"]) == ("no_disponible", "D2")
    assert "status" not in payloads.kpi("y", "Y", 1.0)                         # opcional: no aparece si no se da
    with pytest.raises(ValueError):
        payloads.kpi("z", "Z", 0.0, status="no_disponible")                   # regla 2: nunca un número
    with pytest.raises(ValueError):
        payloads.kpi("z", "Z", None, status="inventado")
