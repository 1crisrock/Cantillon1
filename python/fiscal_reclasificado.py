"""Flujos fiscales reclasificados en tres grupos (C10). No es una cuenta marxista: redistribuyen un ingreso ya generado.

Los grupos se llaman «c», «v» y «s» por historia de la app; la pantalla los rotula como reclasificación (feedback de Pablo, objeción 2).
Un flujo sin grupo asignado es un error, nunca cae en un grupo por defecto (regla 3).
"""
from __future__ import annotations

GRUPOS = ("c", "v", "s")

GRUPO_DEL_GASTO: dict[str, str] = {
    "ANSES (Pensions)": "v",
    "Public Wages": "v",
    "Health & Education": "v",
    "Energy Subsidies": "c",
    "Transport Subsidies": "c",
    "Provinces": "s",
    "Debt Interest": "s",
    "BCRA Quasi-Fiscal": "s",
    "Other Ministries": "s",
}

GRUPO_DEL_RECURSO: dict[str, str] = {
    "Social Security": "v",
    "IVA (VAT)": "s",
    "Income Tax": "s",
    "Export Duties": "s",
    "Debits & Credits": "s",
    "Inflation Tax": "s",
    "Debt Issuance": "s",
    "Fuel Tax": "s",
    "Other Taxes": "s",
    "PAIS Tax": "s",
}


class FlujoSinClasificar(ValueError):
    """Un flujo no está en la tabla de clasificación."""


def clasificar(nombre: str, tabla: dict, que: str):
    if nombre not in tabla:
        raise FlujoSinClasificar(f"{que}: {nombre!r} no tiene grupo asignado")
    return tabla[nombre]


def agrupar(flujos: dict, lado: str = "destination") -> dict:
    """Suma los gastos (`destination`) o los recursos (`source`) por grupo."""
    clave, tabla = ("sources", GRUPO_DEL_RECURSO) if lado == "source" else ("destinations", GRUPO_DEL_GASTO)
    totales = {g: 0.0 for g in GRUPOS}
    for x in flujos[clave]:
        totales[clasificar(x["name"], tabla, clave)] += x["value"]
    return {"side": lado, **{g: round(v, 2) for g, v in totales.items()}, "total": round(sum(totales.values()), 2)}
