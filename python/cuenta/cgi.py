"""Lectura de la CGI por rama (INDEC, distribución 323.1) desde la fuente congelada.

Es la única puerta a esa fuente para los motores (regla 14, IMD-47): el archivo es
`data/congelado/cgi_323_1.csv` y se verifica su SHA-256 contra el contrato antes de leerlo.
Nada se descarga. Una celda vacía no se completa: la variable falta en ese trimestre.
"""
from __future__ import annotations

import csv
import io
from functools import lru_cache

from . import contrato, fuentes

# Variable del motor → columna del total de la economía en el CSV 323.1
COLUMNAS_TOTAL = {
    "VAB_pb": "total_general_vab_pb",
    "RTA": "total_general_remuneracion_trabajo_asalariado",
    "IMB": "total_general_ingreso_bruto_mixto",
    "OTROS_IMP": "total_general_imp_net_sub_actividad",
    "EBE": "total_general_excedente_explotacion_bruto",
}
_TRIMESTRE = {"01": "Q1", "04": "Q2", "07": "Q3", "10": "Q4"}


def _trimestre(fecha: str) -> str:
    anio, mes = fecha[:4], fecha[5:7]
    if mes not in _TRIMESTRE:
        raise ValueError(f"fecha de trimestre inesperada en la CGI congelada: {fecha!r}")
    return f"{anio}-{_TRIMESTRE[mes]}"


@lru_cache(maxsize=1)
def totales_trimestrales() -> dict[str, dict[str, float]]:
    """{'2024-Q1': {'VAB_pb': …, 'RTA': …, …}} en millones de pesos, trimestral anualizado."""
    f = fuentes.verificar(contrato.cargar(), "cgi_imo")
    return parsear(f.ruta.read_bytes().decode("utf-8-sig"))


def parsear(texto: str) -> dict[str, dict[str, float]]:
    lector = csv.DictReader(io.StringIO(texto))
    faltan = [c for c in COLUMNAS_TOTAL.values() if c not in (lector.fieldnames or [])]
    if faltan or "indice_tiempo" not in (lector.fieldnames or []):
        raise ValueError(f"la CGI congelada no tiene las columnas esperadas: {faltan or ['indice_tiempo']}")
    out: dict[str, dict[str, float]] = {}
    for fila in lector:
        q = _trimestre(fila["indice_tiempo"])
        valores = {var: float(fila[col]) for var, col in COLUMNAS_TOTAL.items()
                   if fila.get(col) not in (None, "")}
        out[q] = valores
    return out
