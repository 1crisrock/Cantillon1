"""Publicación de la cuenta convencional 2024-T1 (fichas D1a, Q8, COB y VAL). Es el único módulo que da a la app valores del motor.

No calcula la cuenta: toma los resultados del motor y los redondea para mostrar. Si el contrato, una fuente o un control falla, no
publica ningún valor. Los textos están en lib/textos/participacion2024.js. Nada de esto es capital variable.
"""
from __future__ import annotations

from decimal import Decimal

from . import motor

BILLON = Decimal(10) ** 6      # de millones de pesos a billones


def _pct(ratio) -> float:
    return round(float(Decimal(str(ratio)) * 100), 1)


def _billones(cuenta: motor.Cuenta, variable: str) -> float:
    return round(float(cuenta.valores[variable][motor.TOTAL].monto / BILLON), 1)


def resumen(cuenta: motor.Cuenta) -> dict:
    ind = cuenta.indicadores
    ajustada = ind["participacion_laboral_ajustada"]
    return {
        "periodo": cuenta.periodo, "validacion": cuenta.validacion["estado"], "estado": ajustada["estado"],
        "participacion_salarial_pct": _pct(ind["participacion_salarial"]["valor"]),
        "participacion_ajustada_pct": _pct(ajustada["valor"]),
        "ingreso_mixto_billones": _billones(cuenta, "IMB_mo"),
        "ingreso_mixto_trabajo_billones": _billones(cuenta, "IMB_trabajo"),
        "cobertura_pct": _pct(ajustada["cobertura"]["ratio_vab"]),
        "sin_ingreso_mixto_pct": _pct(ajustada["cobertura"]["de_la_cual_no_corresponde"]),
        "sensibilidad": [{"alfa": float(a), "pct": _pct(x["valor"])}          # ficha D1a: α es sensibilidad, no método
                         for a, x in ind["participacion_laboral_alpha"]["escenarios"].items()],
    }


def trimestre(periodo: str) -> motor.Cuenta:
    """La cuenta de cualquier trimestre de la fuente, para Chequeos. No frena si un control falla: Chequeos existe para mostrarlo.
    Fuera de 2024-T1 el motor solo calcula la capa convencional (ficha Q9)."""
    return motor.evaluar(periodo=periodo)


def publicar() -> tuple[motor.Cuenta, dict]:
    """La cuenta y su resumen. Lanza ValueError si algún control no pasa."""
    cuenta = motor.evaluar()
    fallan = [k for k, v in cuenta.controles.items() if not v.ok]
    if fallan:
        raise ValueError(f"no se publica: fallan los controles {', '.join(fallan)}")
    return cuenta, resumen(cuenta)
