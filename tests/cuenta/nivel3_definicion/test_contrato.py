"""C5 · nivel 3 (definición): validador del contrato, con contratos rotos a propósito."""
import copy

import pytest

from python.cuenta import contrato, motor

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


def _fuentes_de(nombre, c=REAL, vistos=None):
    """Fuentes de las variables observadas de las que depende un nombre (transitivo)."""
    vistos = vistos if vistos is not None else set()
    if nombre in vistos:
        return set()
    vistos.add(nombre)
    v = c["variables"].get(nombre) or c["indicadores"].get(nombre)
    if v.get("tipo") == "observada":
        return {v["fuente"]}
    out = set()
    for x in v.get("insumos", []):
        for n in ([x] if isinstance(x, str) else next(iter(x.values()))):
            out |= _fuentes_de(n, c, vistos)
    return out


def test_pla_participacion_laboral_de_una_sola_fuente():
    # Ficha PLA (aprobada 2026-12-16)
    assert _fuentes_de("participacion_laboral_ajustada") == {"cgi_insumo_mano_obra"}


def test_pm_control_precios_mercado_en_base_anual():
    # Ficha PM (aprobada 2026-12-16): todos los términos del control son anuales 2024 (regla 5)
    ctrl = REAL["controles"]["precios_mercado"]
    assert ctrl["base"] == "anual_2024"
    pib, suma = ctrl["igual"]
    for n in [pib, *suma["suma"]]:
        assert REAL["variables"][n]["temporalidad"] == "anual", n


def test_nc_regla_no_corresponde_en_el_contrato():
    c = copy.deepcopy(REAL)
    c["no_corresponde"]["tratamiento"] = "no_disponible"
    assert any("no_corresponde" in e for e in contrato.validar(c))


def test_cie_contrato_aprobado_y_todas_las_tolerancias_en_el_contrato():
    """Ficha CIE: el contrato está aprobado y ninguna tolerancia vive en el código."""
    c = contrato.cargar()
    assert c["estado_contrato"] == "aprobado"
    tol = {k: (v["tolerancia"]["tipo"], v["tolerancia"]["valor"]) for k, v in c["controles"].items() if k != "cobertura"}
    assert tol == {"carga_cgi": ("relativa_pct", 0.01), "misma_edicion_cgi": ("absoluta_millones_ars", 0),
                   "entre_fuentes": ("absoluta_millones_ars", 1), "precios_mercado": ("absoluta_millones_ars", 1),
                   "agregacion": ("relativa_pct", 0.0001)}
    for nombre, r in motor.evaluar(c).controles.items():
        assert r.tolerancia == c["controles"][nombre].get("tolerancia"), nombre
