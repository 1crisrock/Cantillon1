"""Controles contables (nivel 2) y de definición económica (nivel 3) del motor (C6).

Un control compara; no corrige ni ajusta. Los que cruzan archivos distintos no usan la lista cerrada de operaciones
(que exige la misma versión de fuente): comparan montos después de verificar unidad y temporalidad.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal

from .tipos import Estado, Valor
from .traza import nombre_rama

MARXISTAS = ("capital_constante_consumido", "capital_variable", "plusvalia", "tasa_explotacion",
             "composicion_capital", "tasa_ganancia", "balances_reproduccion")
DISTRIBUCION_VAB = {"VAB", "RTA", "IMB", "OINS", "EBE", "VAB_mo", "RTA_mo", "IMB_mo", "IMB_trabajo"}


@dataclass
class Resultado:
    control: str
    ok: bool
    tolerancia: dict | None = None
    filas: list[dict] = field(default_factory=list)
    errores: list[str] = field(default_factory=list)


def _diferencia(izq: list[Valor], der: list[Valor]) -> tuple[Decimal | None, Decimal | None, str | None]:
    """(Σ izq − Σ der, Σ izq, error). Verifica base común antes de restar (regla 5)."""
    todos = izq + der
    for campo in ("unidad", "rama"):
        if len({getattr(v, campo) for v in todos}) > 1:
            return None, None, f"distinto {campo}"
    malos = [v for v in todos if not v.ok]
    if malos:
        return None, None, f"insumo {malos[0].estado.value}: {malos[0].motivo}"
    a, b = sum((v.monto for v in izq), Decimal(0)), sum((v.monto for v in der), Decimal(0))
    return a - b, a, None


def comparar(control: str, pares: list[tuple[list[Valor], list[Valor]]], tolerancia: dict) -> Resultado:
    r = Resultado(control, True, tolerancia)
    tope = Decimal(str(tolerancia["valor"]))
    for izq, der in pares:
        dif, base, error = _diferencia(izq, der)
        rama = nombre_rama(izq[0].rama)
        if error is None and len({v.temporalidad for v in izq + der}) > 1:
            error = "distinta temporalidad"
        if error:
            pasa = False
        elif tolerancia["tipo"] == "relativa_pct":
            pasa = abs(dif) * 100 <= tope * abs(base)
        elif tolerancia["tipo"] == "absoluta_millones_ars":
            # Tolerancia 0: igualdad exacta en doble precisión, que es como el xls guarda los números.
            pasa = float(base) == float(base - dif) if tope == 0 else abs(dif) <= tope
        else:
            pasa, error = False, f"tipo de tolerancia desconocido: {tolerancia['tipo']!r}"
        r.filas.append({"rama": rama, "diferencia": None if dif is None else str(dif), "ok": pasa, "error": error})
        if not pasa:
            r.ok = False
            r.errores.append(f"{rama}: {error or f'diferencia {dif}'}")
    if not pares:
        r.ok, r.errores = False, ["sin comparaciones"]
    return r


def promedio_anual(trimestres: list[dict], rama: str | None) -> Valor:
    """Promedio de cuatro trimestres anualizados = valor del año (ficha EF). Solo para el control `entre_fuentes`."""
    vs = [t[rama] for t in trimestres]
    if len(vs) != 4 or any(v.temporalidad != "anualizado" for v in vs):
        raise ValueError("el promedio anual exige cuatro trimestres anualizados")
    malo = next((v for v in vs if not v.ok), None)
    if malo:
        return Valor(None, malo.unidad, "anual", malo.estado, malo.version_fuente, rama, malo.motivo)
    return Valor(sum((v.monto for v in vs), Decimal(0)) / 4, vs[0].unidad, "anual", Estado.OK, vs[0].version_fuente, rama)


# -- Nivel 3: definición económica ------------------------------------------------------------------

def insumos_de(definicion: dict) -> set[str]:
    out: set[str] = set()

    def bajar(xs):
        for x in xs or []:
            if isinstance(x, str):
                out.add(x)
            elif isinstance(x, dict):
                for sub in x.values():
                    bajar(sub if isinstance(sub, list) else [sub])
    bajar(definicion.get("insumos"))
    bajar([definicion["referencia"]] if "referencia" in definicion else [])
    return out


def dependencias(c: dict, nombre: str) -> set[str]:
    """Todo lo que entra en la fórmula de un nombre, en cualquier nivel. `requiere` no cuenta: no es una fórmula."""
    defs = {**(c.get("variables") or {}), **(c.get("indicadores") or {})}
    vistos: set[str] = set()
    cola = [nombre]
    while cola:
        for d in insumos_de(defs.get(cola.pop(), {})):
            if d not in vistos:
                vistos.add(d)
                cola.append(d)
    return vistos


def errores_de_definicion(c: dict) -> list[str]:
    """Reglas económicas que el contrato no puede violar (pruebas negativas N1, N2, N3 y N4)."""
    err = []
    ind = c.get("indicadores") or {}
    for n in MARXISTAS:
        d = ind.get(n)
        if d is None:
            err.append(f"N2 {n}: falta en el contrato")
        elif d.get("estado") != "no_disponible" or "insumos" in d or "operacion" in d or "referencia" in d:
            err.append(f"N2 {n}: es del Hito B y no puede tener fórmula ni valor")
    dep_c = dependencias(c, "capital_constante_consumido")
    if dep_c & DISTRIBUCION_VAB:
        err.append(f"N1 capital_constante_consumido sale de la distribución del VAB: {sorted(dep_c & DISTRIBUCION_VAB)}")
    dep_s = dependencias(c, "plusvalia")
    if "CCF" in dep_c and "EBE" in dep_s and "CCF" not in dep_s:
        err.append("N4 el CCF está en c y también dentro del EBE bruto de s")
    r = c.get("ramas") or {}
    conjunto = list(r.get("conjunto") or [])
    superpuestas = set(r.get("subtotales_no_sumables") or [])
    for madre, partes in (r.get("aperturas") or {}).items():
        if isinstance(partes, list):
            superpuestas |= set(partes) if madre in conjunto else set()
    if len(conjunto) != len(set(conjunto)) or superpuestas & set(conjunto):
        err.append(f"N3 ramas superpuestas en el conjunto: {sorted(superpuestas & set(conjunto)) or 'repetidas'}")
    return err


def errores_de_resultado(indicadores: dict) -> list[str]:
    """N2 sobre la salida: ningún indicador del Hito B ni no disponible trae un número."""
    return [f"N2 {n}: {i['estado']} con valor" for n, i in indicadores.items()
            if (n in MARXISTAS or i["estado"] in ("no_disponible", "pendiente", "bloqueado")) and i.get("valor") is not None]


def errores_por_alpha(a: dict, b: dict, permitidos: set[str]) -> list[str]:
    """N5: entre dos corridas con distinto α solo puede cambiar lo que depende de D1a."""
    cambian = {n for n in set(a) | set(b) if a.get(n) != b.get(n)}
    return [f"N5 {n}: cambió con α" for n in sorted(cambian - permitidos)]
