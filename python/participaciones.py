"""Participaciones convencionales en el valor agregado, en %, ya redondeadas para mostrar.

Las usan el tutor y la tabla de Marxian Accounts: así nadie divide ni redondea por su cuenta (regla 12 de AGENTS.md).
Es la cuenta de generación del ingreso del INDEC (323.1), sin interpretación marxista: RTA no es v y EBE no es s.

Años y período: cociente de sumas (Σ componente / Σ VAB), el mismo criterio que `bloque_convencional`. No es el
promedio simple de los porcentajes trimestrales, que da distinto: con inflación pesan más los trimestres finales.
"""
from __future__ import annotations

COMPONENTES = ("rta", "imb", "ebe", "oins")
METODO = ("años y período: suma del componente sobre suma del VAB de los trimestres incluidos; "
          "no es el promedio simple de los porcentajes trimestrales")


def _pct(filas: list[dict]) -> dict:
    """% del VAB por componente. None si falta el componente en algún trimestre: nunca 0 (regla 2)."""
    vabs = [f["vab"] for f in filas]
    total = None if any(v is None for v in vabs) else sum(vabs)
    salida = {}
    for k in COMPONENTES:
        valores = [f[k] for f in filas]
        salida[k] = round(100 * sum(valores) / total, 1) if total and None not in valores else None
    return salida


def _trimestre(q: str) -> str:
    return q.replace("-Q", "-T")  # formato de la ficha Q10


def participaciones(trimestral: list[dict]) -> dict:
    """`trimestral`: filas de `bloque_convencional` (q, rta, imb, ebe, oins, vab)."""
    filas = sorted(trimestral, key=lambda f: f["q"])
    if not filas:
        raise ValueError("participaciones: no hay trimestres")
    por_anio = []
    for anio in sorted({f["q"][:4] for f in filas}):
        del_anio = [f for f in filas if f["q"].startswith(anio)]
        por_anio.append({"anio": int(anio), "trimestres": [_trimestre(f["q"]) for f in del_anio],
                         "completo": len(del_anio) == 4, **_pct(del_anio)})
    return {
        "unidad": "% del valor agregado bruto a precios básicos",
        "metodo": METODO,
        "por_trimestre": [{"trimestre": _trimestre(f["q"]), **_pct([f])} for f in filas],
        "por_anio": por_anio,
        "periodo": {"desde": _trimestre(filas[0]["q"]), "hasta": _trimestre(filas[-1]["q"]),
                    "trimestres": len(filas), **_pct(filas)},
    }
