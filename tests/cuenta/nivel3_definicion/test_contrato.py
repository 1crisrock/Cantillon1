"""C5 · nivel 3 (definición): validador del contrato, con contratos rotos a propósito."""
import copy

import pytest

from python.cuenta import contrato

REAL = contrato.cargar()


def test_contrato_real_solo_falla_por_pendientes_conocidos():
    # El motor se niega a arrancar mientras queden PENDIENTE (fuente de PIB_PM/IPN y dos tolerancias).
    assert sorted(contrato.validar(REAL)) == sorted([
        "campo PENDIENTE: variables.PIB_PM.fuente",
        "campo PENDIENTE: variables.IPN.fuente",
        "campo PENDIENTE: controles.entre_fuentes.tolerancia.valor",
        "campo PENDIENTE: controles.precios_mercado.tolerancia.valor",
    ])
    with pytest.raises(contrato.ContratoInvalido):
        contrato.exigir_valido(REAL)


def _sin_pendientes():
    c = copy.deepcopy(REAL)
    c["variables"]["PIB_PM"]["fuente"] = "produccion"
    c["variables"]["IPN"]["fuente"] = "produccion"
    c["controles"]["entre_fuentes"]["tolerancia"]["valor"] = 1
    c["controles"]["precios_mercado"]["tolerancia"]["valor"] = 1
    return c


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
    "calculable que depende de no disponible": lambda c: c["indicadores"].update(
        horas={"operacion": "cociente", "insumos": ["HA", "HNA"], "estado": "calculable"}),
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
