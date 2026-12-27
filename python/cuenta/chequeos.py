"""Validaciones que muestra la pantalla Chequeos. Un único JSON por stdout: `python3 -m python.cuenta.chequeos`.

Informa si cada control pasa, su diferencia y su tolerancia. **Nunca** los montos de c, v, s ni sus cocientes: siguen sin validar
(lo vigila tests/cuenta/nivel2_contabilidad/test_marxista_2023.py). Los textos están en lib/textos/controles.js, por `id`.

Estados: ok | falla | pendiente (falta hacerlo).
"""
from __future__ import annotations

import json
import sys

from . import marxista
from .fuentes import RAIZ

SEGUNDO_CALCULO = RAIZ / "data" / "controles" / "segundo_calculo_v_2023.json"
# Lo que ninguna prueba automática puede dar por hecho. Se saca de la lista cuando se hace y queda documentado.
PENDIENTES = ("revision_humana", "planilla_2024t1")


def _item(c: marxista.Control) -> dict:
    # El redondeo es solo para mostrar; `estado` se decide con la diferencia completa.
    return {"id": c.id, "estado": "ok" if c.ok else "falla", "diferencia": round(abs(c.diferencia), 4) + 0.0, "tolerancia": c.tolerancia,
            "tipo": c.tipo, "detalle": c.detalle}


def segundo_calculo(cuenta: marxista.CuentaMarxista, contrato: dict) -> marxista.Control:
    """v del motor contra v de un segundo cálculo, hecho sin ver este código. El archivo guarda proporciones sobre la RTA total."""
    datos = json.loads(SEGUNDO_CALCULO.read_text(encoding="utf-8"))
    cgi = marxista.Cgi(contrato)
    rta_total = sum(cgi("RTA", x) for x in contrato["ramas_cou"])
    otro = sum(x["asalariados"] + x["cuentapropistas"] for x in datos["v_sobre_rta_total"].values()) * rta_total
    t = contrato["controles"]["segundo_calculo_v"]
    return marxista.Control("segundo_calculo_v", 100 * (otro / cuenta.v - 1), float(t["tolerancia"]), t["tipo"])


def informe() -> dict:
    contrato = marxista.cargar()
    base = {"periodo": contrato["periodo"], "validacion": contrato["validacion"]["estado"], "comparten": list(marxista.COMPARTIDOS),
            "pendientes": [{"id": x, "estado": "pendiente"} for x in PENDIENTES]}
    try:
        cuenta = marxista.evaluar(contrato)
    except marxista.Bloqueado as exc:
        return {**base, "estado": "falla", "controles": [], "error": str(exc)}
    items = [_item(x) for x in [*cuenta.controles, segundo_calculo(cuenta, contrato)]]
    return {**base, "estado": "ok" if all(x["estado"] == "ok" for x in items) else "falla", "controles": items}


if __name__ == "__main__":
    try:
        doc = informe()
    except Exception as exc:  # noqa: BLE001 — siempre un JSON por stdout; la pantalla lo muestra como error
        doc = {"estado": "error", "error": f"{type(exc).__name__}: {exc}", "controles": [], "pendientes": []}
    sys.stdout.write(json.dumps(doc, ensure_ascii=False, allow_nan=False))
