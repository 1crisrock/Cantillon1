"""Indicadores del contrato (C6). Solo los convencionales tienen valor; los marxistas salen `no_disponible`."""
from __future__ import annotations

from decimal import Decimal

from .d1a import Cobertura, estado_parcial
from .operaciones import UNIDAD_RATIO, cociente, producto, suma
from .tipos import Estado, Valor


def participacion_con_alpha(rta: Valor, imb: Valor, vab: Valor, alpha: Decimal) -> Valor:
    """(RTA + α × IMB) / VAB. Sensibilidad de D1a, no método (ficha D1a)."""
    if not Decimal(0) <= alpha <= Decimal(1):
        raise ValueError(f"α fuera de [0, 1]: {alpha}")
    factor = Valor(alpha, UNIDAD_RATIO, imb.temporalidad, Estado.OK, imb.version_fuente, imb.rama)
    return cociente(suma(rta, producto(imb, factor)), vab)


def salida(v: Valor, tipo: str, **extra) -> dict:
    return {"valor": None if v.monto is None else str(v.monto), "estado": v.estado.value, "tipo": tipo,
            "unidad": v.unidad, "temporalidad": v.temporalidad, "motivo": v.motivo, **extra}


def salida_d1a(v: Valor, tipo: str, cob: Cobertura) -> dict:
    """`tipo` es la clase del contrato (escenario); `estado`, la regla de la ficha Q8 (parcial)."""
    texto = lambda x: None if x is None else str(x)
    return {**salida(v, tipo), "estado": estado_parcial(v),
            "cobertura": {"ratio_vab": texto(cob.ratio), "de_la_cual_no_corresponde": texto(cob.ratio_no_corresponde),
                          "ramas_calculadas": list(cob.calculadas), "ramas_pendientes": cob.pendientes}}
