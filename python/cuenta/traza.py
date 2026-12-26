"""Traza del motor (C6): un registro por cada valor leído, calculado o controlado."""
from __future__ import annotations

from dataclasses import dataclass, field

from .tipos import NO_CORRESPONDE, Valor


def nombre_rama(rama: str | None) -> str:
    return "total" if rama is None else rama


@dataclass
class Traza:
    nodos: list[dict] = field(default_factory=list)

    def anotar(self, variable: str, valor: Valor, operacion: str, insumos: list[tuple[str, Valor]] = (), **extra) -> Valor:
        self.nodos.append({
            "variable": variable, "rama": nombre_rama(valor.rama), "operacion": operacion,
            "insumos": [{"variable": n, "rama": nombre_rama(v.rama), "version": v.version_fuente} for n, v in insumos],
            "resultado": None if valor.monto is None else str(valor.monto),
            "unidad": valor.unidad, "temporalidad": valor.temporalidad, "estado": valor.estado.value,
            "version": valor.version_fuente, "no_corresponde": valor.motivo == NO_CORRESPONDE, "motivo": valor.motivo, **extra})
        return valor

    def de(self, variable: str, rama: str | None = None) -> dict:
        (n,) = [x for x in self.nodos if x["variable"] == variable and x["rama"] == nombre_rama(rama)]
        return n
