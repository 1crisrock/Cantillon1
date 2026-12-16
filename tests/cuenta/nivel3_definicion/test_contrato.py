"""C5 · nivel 3 (definición): validador del contrato, con contratos rotos a propósito."""
import copy

import pytest

from python.cuenta import contrato

REAL = contrato.cargar()


def test_contrato_real_es_valido():
    # Invertido por las fichas IPN y TOL (aprobadas 2026-12-15): antes fallaba por 4 PENDIENTE conocidos.
    assert contrato.validar(REAL) == []
    contrato.exigir_valido(REAL)


def _sin_pendientes():
    return copy.deepcopy(REAL)


def test_contrato_completo_es_valido():
    assert contrato.validar(_sin_pendientes()) == []


def _rompe(f):
    c = _sin_pendientes()
    f(c)
    return contrato.validar(c)


ROTOS = {
    "operacion fuera de la lista": lambda c: c["variables"]["CI"].update(operacion="exp"),
    "lista ampliada": lambda c: c["operaciones_permitidas"].append("exp"),
    "ecuacion en texto libre": lambda c: c["variables"]["CI"].update(insumos=["VBP - VAB_P"]),
    "insumo inexistente": lambda c: c["variables"]["CI"].update(insumos=["VBP", "NO_EXISTE"]),
    "ciclo": lambda c: c["variables"].update(
        X={"tipo": "derivada", "operacion": "suma", "insumos": ["Y", "VAB"], "unidad": "millones_ars",
           "temporalidad": "anualizado", "ambito": "total"},
        Y={"tipo": "derivada", "operacion": "suma", "insumos": ["X", "VAB"], "unidad": "millones_ars",
           "temporalidad": "anualizado", "ambito": "total"}),
    "calculable que depende de no disponible": lambda c: (
        c["variables"]["HNA"].update(fuente="no_disponible"),
        c["indicadores"].update(horas={"operacion": "cociente", "insumos": ["HA", "HNA"], "estado": "calculable"})),
    "no_disponible con formula": lambda c: c["indicadores"]["plusvalia"].update(operacion="resta", insumos=["VAB", "RTA"]),
    "fuente no declarada": lambda c: c["variables"]["VAB"].update(fuente="otra"),
    "falta temporalidad": lambda c: c["variables"]["VAB"].pop("temporalidad"),
    "observada con operacion": lambda c: c["variables"]["VAB"].update(operacion="suma"),
    "pendiente nuevo": lambda c: c["fuentes"]["cgi_imo"].update(sha256="PENDIENTE"),
}


@pytest.mark.parametrize("caso", sorted(ROTOS))
def test_contratos_rotos_fallan(caso):
    assert contrato.validar(_sin_pendientes()) == []   # control: el contrato base es válido
    assert _rompe(ROTOS[caso]) != [], caso
