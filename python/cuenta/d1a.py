"""D1a: trabajo de los no asalariados dentro del ingreso mixto (fichas D1a, Q8, NC y MN2).

Por rama: min((RTA / HA) × HNA, IMB). El total es la suma de las ramas calculadas: el mínimo no se reaplica.
En enseñanza (M) y salud (N) se calcula por apertura, pública y privada, y se suma.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
from decimal import Decimal

from .operaciones import cociente, salario_equivalente_hora, suma
from .tipos import NO_CORRESPONDE, Estado, Valor
from .traza import Traza


@dataclass(frozen=True)
class Cobertura:
    """Peso, en el VAB, de las ramas calculadas. Ficha Q8: el total sale siempre `parcial`, sin umbral."""
    ratio: Decimal | None
    ratio_no_corresponde: Decimal | None   # parte de `ratio` sin ingreso mixto («///»): ramas y aperturas (ficha COB)
    calculadas: tuple[str, ...]
    pendientes: dict[str, str]             # rama -> motivo
    estado: str = "parcial"


def sumar_ramas(valores: list[Valor]) -> Valor:
    """Suma de ramas ya calculadas → total (rama None). Exige misma unidad, temporalidad y versión."""
    al_total = [replace(v, rama=None, motivo=None) for v in valores]
    return al_total[0] if len(al_total) == 1 else suma(*al_total)


def imb_trabajo(rta: dict, ha: dict, hna: dict, imb: dict, vab: dict, ramas: list[str],
                aperturas: dict[str, list[str]], traza: Traza, nombre: str = "IMB_trabajo") -> tuple[dict, Cobertura]:
    def calcular(j: str) -> Valor:
        ins = [("RTA_mo", rta[j]), ("HA", ha[j]), ("HNA", hna[j]), ("IMB_mo", imb[j])]
        v = salario_equivalente_hora(*(x for _, x in ins))
        if v.ok and imb[j].motivo == NO_CORRESPONDE:
            v = replace(v, motivo=NO_CORRESPONDE)
        return traza.anotar(nombre, v, "salario_equivalente_hora", ins)

    out: dict[str | None, Valor] = {}
    for j in ramas:
        if j in aperturas:
            partes = [calcular(a) for a in aperturas[j]]
            out.update({p.rama: p for p in partes})
            v = suma(*(replace(p, rama=j, motivo=None if p.ok else p.motivo) for p in partes))
            out[j] = traza.anotar(nombre, v, "suma", [(nombre, p) for p in partes])
        else:
            out[j] = calcular(j)

    buenas = [j for j in ramas if out[j].ok]
    pendientes = {j: f"{out[j].estado.value}: {out[j].motivo}" for j in ramas if not out[j].ok}
    if not buenas:
        base = out[ramas[0]]
        out[None] = replace(base, rama=None, motivo="ninguna rama calculada")
        traza.anotar(nombre, out[None], "suma_ramas")
        return out, Cobertura(None, None, (), pendientes)

    out[None] = traza.anotar(nombre, sumar_ramas([out[j] for j in buenas]), "suma_ramas", [(nombre, out[j]) for j in buenas],
                             ramas_pendientes=sorted(pendientes))

    def peso(js: list[str]) -> Decimal | None:
        if not js:
            return Decimal(0)
        return cociente(sumar_ramas([vab[j] for j in js]), sumar_ramas([vab[j] for j in ramas])).monto
    # En M y N solo la parte pública es «///»: se mira cada apertura, no la rama entera.
    nc = [x for j in buenas for x in aperturas.get(j, [j]) if out[x].motivo == NO_CORRESPONDE]
    return out, Cobertura(peso(buenas), peso(nc), tuple(buenas), pendientes)


def estado_parcial(total: Valor) -> str:
    """Estado publicado del total (ficha Q8): `parcial` si hay valor; si no, el estado del motor."""
    return "parcial" if total.estado is Estado.OK else total.estado.value
