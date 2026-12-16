"""Tipos del motor: Valor, Estado y Periodo (formato 2024-T1, ficha Q10)."""
from __future__ import annotations

import re
from dataclasses import dataclass
from decimal import Decimal
from enum import Enum


class Estado(str, Enum):
    OK = "ok"
    NO_DISPONIBLE = "no_disponible"   # no hay dato o no hay fórmula
    PENDIENTE = "pendiente"           # falta una regla (p. ej. IMB < 0 en D1a)
    BLOQUEADO = "bloqueado"           # un control falló (p. ej. entre_fuentes)


# Gravedad al propagar: si hay varios insumos no-ok, manda el más grave.
GRAVEDAD = {Estado.OK: 0, Estado.PENDIENTE: 1, Estado.NO_DISPONIBLE: 2, Estado.BLOQUEADO: 3}

TEMPORALIDADES = {"trimestre", "anualizado", "anual"}


class ValorInvalido(ValueError):
    pass


@dataclass(frozen=True)
class Valor:
    """Un dato o resultado del motor. Si no está `ok`, `monto` es None: nunca 0 (regla 2)."""
    monto: Decimal | None
    unidad: str
    temporalidad: str
    estado: Estado
    version_fuente: str | None
    rama: str | None
    motivo: str | None = None

    def __post_init__(self):
        if not isinstance(self.estado, Estado):
            raise ValorInvalido(f"estado inválido: {self.estado!r}")
        if self.temporalidad not in TEMPORALIDADES:
            raise ValorInvalido(f"temporalidad inválida: {self.temporalidad!r}")
        if self.estado is Estado.OK:
            if not isinstance(self.monto, Decimal):
                raise ValorInvalido(f"un Valor ok exige monto Decimal, no {type(self.monto).__name__}")
            if not self.monto.is_finite():
                raise ValorInvalido(f"monto no finito: {self.monto}")
        elif self.monto is not None:
            raise ValorInvalido(f"un Valor {self.estado.value} no lleva monto (nunca 0 ni estimado)")

    @property
    def ok(self) -> bool:
        return self.estado is Estado.OK


def a_decimal(texto: str) -> Decimal:
    """Convierte un número leído de una fuente; rechaza vacíos, NaN e infinitos (nota C2.2b para C5)."""
    if texto is None or str(texto).strip() == "":
        raise ValorInvalido("dato vacío")
    d = Decimal(str(texto).strip())
    if not d.is_finite():
        raise ValorInvalido(f"dato no finito: {texto!r}")
    return d


_PERIODO = re.compile(r"^(\d{4})-T([1-4])$")


@dataclass(frozen=True, order=True)
class Periodo:
    """Trimestre en el formato del contrato, la API y la UI: `2024-T1` (ficha Q10)."""
    anio: int
    trimestre: int

    @classmethod
    def parse(cls, texto: str) -> "Periodo":
        m = _PERIODO.match(texto or "")
        if not m:
            raise ValorInvalido(f"período inválido {texto!r}: el formato es AAAA-Tn (ficha Q10)")
        return cls(int(m.group(1)), int(m.group(2)))

    @classmethod
    def desde_indice_tiempo(cls, fecha: str) -> "Periodo":
        """Convierte `indice_tiempo` de datos.gob.ar (`2024-01-01`) al formato del contrato."""
        m = re.match(r"^(\d{4})-(01|04|07|10)-01$", fecha or "")
        if not m:
            raise ValorInvalido(f"indice_tiempo no trimestral: {fecha!r}")
        return cls(int(m.group(1)), {"01": 1, "04": 2, "07": 3, "10": 4}[m.group(2)])

    def __str__(self) -> str:
        return f"{self.anio}-T{self.trimestre}"
