"""Operaciones de lista cerrada del motor (C5). **Revisión manual obligatoria** (AGENTS.md).

Reglas:
- Solo estas operaciones existen; el contrato no puede pedir otra (regla 1).
- Los insumos deben coincidir en unidad, temporalidad, versión de fuente y rama;
  si no, `OperacionError` (regla 5). Nunca se convierte en silencio.
- Un insumo no `ok` propaga su estado (el más grave) y el resultado no lleva monto (regla 2).
- Ningún caso límite devuelve 0: queda `pendiente` o `no_disponible` con su motivo.
"""
from __future__ import annotations

from decimal import Decimal

from .tipos import GRAVEDAD, Estado, Valor

LISTA_CERRADA = ("suma", "resta", "producto", "cociente", "minimo", "salario_equivalente_hora")

UNIDAD_RATIO = "ratio"


class OperacionError(ValueError):
    """Insumos incompatibles: es un error de especificación, no un dato faltante."""


def _no_ok(insumos: list[Valor]) -> Valor | None:
    malos = [v for v in insumos if not v.ok]
    if not malos:
        return None
    peor = max(malos, key=lambda v: GRAVEDAD[v.estado])
    return peor


def _exigir_iguales(insumos: list[Valor], campos: tuple[str, ...]) -> None:
    for campo in campos:
        vals = {getattr(v, campo) for v in insumos}
        if len(vals) > 1:
            raise OperacionError(f"insumos con distinto {campo}: {sorted(map(str, vals))}")


def _resultado(base: Valor, monto: Decimal | None, *, unidad: str | None = None,
               estado: Estado = Estado.OK, motivo: str | None = None) -> Valor:
    return Valor(monto=monto, unidad=unidad or base.unidad, temporalidad=base.temporalidad,
                 estado=estado, version_fuente=base.version_fuente, rama=base.rama, motivo=motivo)


def _propagado(base: Valor, peor: Valor, unidad: str | None = None) -> Valor:
    return _resultado(base, None, unidad=unidad, estado=peor.estado,
                      motivo=peor.motivo or f"insumo {peor.estado.value}")


CAMPOS = ("unidad", "temporalidad", "version_fuente", "rama")


def suma(*insumos: Valor) -> Valor:
    if len(insumos) < 2:
        raise OperacionError("suma exige al menos dos insumos")
    _exigir_iguales(list(insumos), CAMPOS)
    peor = _no_ok(list(insumos))
    if peor:
        return _propagado(insumos[0], peor)
    return _resultado(insumos[0], sum((v.monto for v in insumos), Decimal(0)))


def resta(a: Valor, b: Valor) -> Valor:
    _exigir_iguales([a, b], CAMPOS)
    peor = _no_ok([a, b])
    if peor:
        return _propagado(a, peor)
    return _resultado(a, a.monto - b.monto)


def minimo(a: Valor, b: Valor) -> Valor:
    _exigir_iguales([a, b], CAMPOS)
    peor = _no_ok([a, b])
    if peor:
        return _propagado(a, peor)
    return _resultado(a, min(a.monto, b.monto))


def cociente(num: Valor, den: Valor) -> Valor:
    """num / den con la misma unidad, temporalidad, versión y rama → `ratio`."""
    _exigir_iguales([num, den], CAMPOS)
    peor = _no_ok([num, den])
    if peor:
        return _propagado(num, peor, unidad=UNIDAD_RATIO)
    if den.monto == 0:
        return _resultado(num, None, unidad=UNIDAD_RATIO, estado=Estado.NO_DISPONIBLE,
                          motivo="denominador igual a 0")
    return _resultado(num, num.monto / den.monto, unidad=UNIDAD_RATIO)


def producto(a: Valor, factor: Valor) -> Valor:
    """a × factor, donde factor es un `ratio` (sin unidad). Conserva la unidad de `a`."""
    if factor.unidad != UNIDAD_RATIO:
        raise OperacionError(f"producto exige un factor {UNIDAD_RATIO}, no {factor.unidad!r}")
    _exigir_iguales([a, factor], ("temporalidad", "version_fuente", "rama"))
    peor = _no_ok([a, factor])
    if peor:
        return _propagado(a, peor)
    return _resultado(a, a.monto * factor.monto)


def salario_equivalente_hora(rta: Valor, ha: Valor, hna: Valor, imb: Valor) -> Valor:
    """IMB_trabajo de una rama: min((RTA / HA) × HNA, IMB) (contrato, variable IMB_trabajo).

    Solo por rama; el total es la suma de ramas y el mínimo no se reaplica (lo hace el motor, C6).
    Casos límite (contrato: `pendiente_de_regla_o_cobertura`): IMB < 0 o HA ≤ 0 → `pendiente`.
    """
    _exigir_iguales([rta, imb], CAMPOS)
    _exigir_iguales([ha, hna], CAMPOS)
    _exigir_iguales([rta, ha], ("temporalidad", "version_fuente", "rama"))
    if rta.rama is None:
        raise OperacionError("salario_equivalente_hora se aplica por rama, no al total")
    peor = _no_ok([rta, ha, hna, imb])
    if peor:
        return _propagado(rta, peor)
    if imb.monto < 0:
        return _resultado(rta, None, estado=Estado.PENDIENTE, motivo="IMB negativo: pendiente de regla o cobertura")
    if ha.monto <= 0:
        return _resultado(rta, None, estado=Estado.PENDIENTE, motivo="horas asalariadas nulas: pendiente de regla o cobertura")
    if hna.monto < 0:
        return _resultado(rta, None, estado=Estado.PENDIENTE, motivo="horas no asalariadas negativas: pendiente de regla o cobertura")
    equivalente = (rta.monto / ha.monto) * hna.monto
    return _resultado(rta, min(equivalente, imb.monto))


OPERACIONES = {
    "suma": suma, "resta": resta, "producto": producto, "cociente": cociente,
    "minimo": minimo, "salario_equivalente_hora": salario_equivalente_hora,
}
assert tuple(OPERACIONES) == LISTA_CERRADA
