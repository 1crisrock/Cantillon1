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



def _rama(f: dict) -> dict:
    """Un número con un decimal, o un rango en enteros si la rama no se puede medir bien (agro)."""
    (e0, e1), (p0, p1) = f["excedente"], f["por_peso_de_v"]
    d = 1 if e0 == e1 else 0
    return {"id": f["id"], "rango": e0 != e1, "billones": [round(e0 / BILLON, d), round(e1 / BILLON, d)], "por_peso_de_v": [round(p0, d), round(p1, d)]}


def _ganancia(g: dict) -> dict:
    """Solo el rango, a la decena: el valor central no se publica (ficha TG, punto 1)."""
    return {"tasa_pct": [int(round(f(g["tasa_pct"].values()), -1)) for f in (min, max)],
            "ganancia": round(g["ganancia"] / BILLON), "capital_circulante": round(g["capital_circulante"] / BILLON),
            "capital_fijo": [round(f(g["capital_fijo"].values()) / BILLON) for f in (min, max)]}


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
        "ramas": [_rama(x) for x in marxista.excedente_por_rama(cuenta, contrato)],                      # ficha DR
        "metodos": [{"id": x, **{a: _tasa(*vs) for a, vs in y.items()}}                                    # ficha MT
                    for x, y in marxista.otros_metodos(cuenta, contrato).items()],
        "ganancia_industria": _ganancia(marxista.ganancia_industria(cuenta, contrato)),                    # ficha TG
        "variantes": [{"id": x, "tasa_plusvalia_pct": _tasa(v, s)} for x, (v, s) in variantes.items()],
    }


if __name__ == "__main__":
    try:
        doc = publicar()
    except Exception as exc:  # noqa: BLE001 — siempre un JSON por stdout; sin valores si algo falla
        doc = {"estado": "no_disponible", "error": f"{type(exc).__name__}: {exc}"}
    sys.stdout.write(json.dumps(doc, ensure_ascii=False, allow_nan=False))
