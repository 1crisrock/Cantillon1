"""c, v, s y tasa de plusvalía de 2023 para la app, como EXPERIMENTALES (ficha PUB). `python3 -m python.cuenta.publicacion`.

Solo publica si todos los controles pasan, incluido el segundo cálculo de v. Redondea: billones con un decimal y tasas a la decena,
para no mostrar una precisión que no hay. Los textos están en lib/textos/cuenta2023.js, por clave.
"""
from __future__ import annotations

import json
import sys

from . import chequeos, marxista

BILLON = 1e6   # de millones de pesos a billones


def _tasa(v: float, s: float) -> int:
    return int(round(100 * s / v, -1))


def publicar() -> dict:
    contrato = marxista.cargar()
    base = {"periodo": contrato["periodo"], "estado": "experimental", "unidad": "billones_ars"}
    if chequeos.informe()["estado"] != "ok":
        return {**base, "estado": "no_disponible"}
    cuenta = marxista.evaluar(contrato)
    otro = cuenta.v * (1 + chequeos.segundo_calculo(cuenta, contrato).diferencia / 100)
    variantes = {**marxista.sensibilidades(cuenta, contrato), "segundo_calculo": (otro, cuenta.v + cuenta.s - otro)}
    return {
        **base,
        "c": round(cuenta.c / BILLON, 1), "v": round(cuenta.v / BILLON, 1), "s": round(cuenta.s / BILLON, 1),
        "tasa_plusvalia_pct": _tasa(cuenta.v, cuenta.s),
        "renglones": [{"id": x, "billones": round(y / BILLON, 1), "pct_s": round(100 * y / cuenta.s)}
                      for x, y in sorted(cuenta.renglones.items(), key=lambda i: -i[1])],
        "variantes": [{"id": x, "tasa_plusvalia_pct": _tasa(v, s)} for x, (v, s) in variantes.items()],
    }


if __name__ == "__main__":
    try:
        doc = publicar()
    except Exception as exc:  # noqa: BLE001 — siempre un JSON por stdout; sin valores si algo falla
        doc = {"estado": "no_disponible", "error": f"{type(exc).__name__}: {exc}"}
    sys.stdout.write(json.dumps(doc, ensure_ascii=False, allow_nan=False))
