"""Pruebas negativas (N1 a N5): errores puestos a propósito que el motor tiene que rechazar. Las usa Chequeos (C8).

Cada una rompe una copia del contrato o del resultado y comprueba que se detecta. No toca los archivos ni publica valores.
Los tests de tests/cuenta/nivel3_definicion/test_motor.py cubren más variantes de cada una.
"""
from __future__ import annotations

import copy

from . import contrato as contrato_mod
from . import controles as ctl
from . import motor
from .operaciones import OperacionError


def _detecta(real: dict, prueba: str, romper) -> bool:
    roto = copy.deepcopy(real)
    romper(roto)
    return any(e.startswith(prueba) for e in ctl.errores_de_definicion(roto))


def _n1(c: dict) -> None:
    c["indicadores"]["capital_constante_consumido"] = {"operacion": "resta", "insumos": ["VAB", "RTA"], "estado": "calculable"}


def _n4(c: dict) -> None:
    c["variables"]["CCF"] = {**c["variables"]["VBP"]}
    c["indicadores"]["capital_constante_consumido"] = {"operacion": "suma", "insumos": ["CI", "CCF"], "estado": "calculable"}
    c["indicadores"]["plusvalia"] = {"operacion": "resta", "insumos": ["EBE", "OINS"], "estado": "calculable"}


def _n3_mezcla(real: dict) -> bool:
    roto = copy.deepcopy(real)
    roto["indicadores"]["mezcla"] = {"operacion": "suma", "insumos": ["VBP", "VAB"], "estado": "calculable"}   # anual + anualizado
    try:
        motor.evaluar(roto)
    except OperacionError:
        return True
    return False


def correr() -> dict[str, bool]:
    """{prueba: se detectó el error}. Siempre sobre 2024-T1, el único período con todas las capas."""
    real = contrato_mod.cargar()
    cuenta, otra = motor.evaluar(real), motor.evaluar(real, alphas=("0.2",))
    con_numero = {**cuenta.indicadores, "plusvalia": {**cuenta.indicadores["plusvalia"], "valor": "0"}}
    solo_alfa = {"participacion_laboral_alpha"}
    cambiada = {**otra.indicadores, "participacion_salarial": {**otra.indicadores["participacion_salarial"], "valor": "0.9"}}
    return {
        "N1_c_como_residuo": _detecta(real, "N1", _n1),
        "N2_no_disponible_con_numero": bool(ctl.errores_de_resultado(con_numero)) and not ctl.errores_de_resultado(cuenta.indicadores),
        "N3_bases_o_ramas_mezcladas": _n3_mezcla(real) and _detecta(real, "N3", lambda c: c["ramas"]["conjunto"].append("M_privada")),
        "N4_desgaste_dos_veces": _detecta(real, "N4", _n4),
        "N5_alfa_cambia_otra_cosa": bool(ctl.errores_por_alpha(cuenta.indicadores, cambiada, solo_alfa))
                                    and not ctl.errores_por_alpha(cuenta.indicadores, otra.indicadores, solo_alfa),
    }
