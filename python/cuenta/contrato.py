"""Validador del contrato `spec/cuenta_referencia_2024T1.yaml` (C5).

El motor se niega a arrancar si el contrato no es válido. Lo que se verifica:
- ningún campo `PENDIENTE`;
- solo operaciones de la lista cerrada, y ninguna ecuación en texto libre;
- cada variable con tipo, unidad, temporalidad y ámbito; las observadas con una fuente declarada
  (o `no_disponible`); las derivadas con operación e insumos existentes;
- sin ciclos entre variables e indicadores;
- ningún indicador `calculable` que dependa de algo no disponible;
- los indicadores `no_disponible` no tienen fórmula.
"""
from __future__ import annotations

import re
from pathlib import Path

import yaml

from .operaciones import LISTA_CERRADA
from .tipos import TEMPORALIDADES

RUTA = Path(__file__).resolve().parents[2] / "spec" / "cuenta_referencia_2024T1.yaml"

CAMPOS_VARIABLE = ("tipo", "unidad", "temporalidad", "ambito")
TIPOS_VARIABLE = {"observada", "derivada", "escenario"}
# Un nombre es un identificador; cualquier otro carácter sugiere una fórmula escrita como texto.
_IDENT = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


class ContratoInvalido(ValueError):
    def __init__(self, errores: list[str]):
        self.errores = errores
        super().__init__("contrato inválido:\n- " + "\n- ".join(errores))


def cargar(ruta: Path | str = RUTA) -> dict:
    return yaml.safe_load(Path(ruta).read_text(encoding="utf-8"))


def _pendientes(nodo, ruta=""):
    if isinstance(nodo, dict):
        for k, v in nodo.items():
            yield from _pendientes(v, f"{ruta}.{k}" if ruta else str(k))
    elif isinstance(nodo, list):
        for i, v in enumerate(nodo):
            yield from _pendientes(v, f"{ruta}[{i}]")
    elif nodo == "PENDIENTE":
        yield ruta


def _refs(insumos, errores: list[str], donde: str, permitidas: set[str]) -> list[str]:
    """Nombres referenciados por una lista de insumos (admite {op: [..]} anidado)."""
    nombres: list[str] = []
    for x in insumos or []:
        if isinstance(x, str):
            if not _IDENT.match(x):
                errores.append(f"{donde}: insumo {x!r} no es un nombre (¿ecuación en texto libre?)")
            else:
                nombres.append(x)
        elif isinstance(x, dict) and len(x) == 1:
            (op, sub), = x.items()
            if op not in permitidas:
                errores.append(f"{donde}: operación anidada {op!r} fuera de la lista cerrada")
            if op == "suma_ramas":
                continue
            nombres += _refs(sub, errores, donde, permitidas)
        else:
            errores.append(f"{donde}: insumo con forma inválida {x!r}")
    return nombres


def validar(c: dict) -> list[str]:
    errores: list[str] = []

    for ruta in _pendientes(c):
        errores.append(f"campo PENDIENTE: {ruta}")

    permitidas = set(c.get("operaciones_permitidas") or [])
    fuera = permitidas - set(LISTA_CERRADA)
    if fuera:
        errores.append(f"operaciones_permitidas fuera de la lista cerrada: {sorted(fuera)}")
    permitidas &= set(LISTA_CERRADA)

    nc = c.get("no_corresponde")
    if not isinstance(nc, dict) or nc.get("tratamiento") != "cero_estructural" or not nc.get("marca"):
        errores.append("no_corresponde: falta la marca o el tratamiento no es cero_estructural (ficha NC)")

    fuentes = set((c.get("fuentes") or {}).keys())
    variables: dict = c.get("variables") or {}
    indicadores: dict = c.get("indicadores") or {}
    deps: dict[str, list[str]] = {}

    for nombre, v in variables.items():
        donde = f"variables.{nombre}"
        if not isinstance(v, dict):
            errores.append(f"{donde}: definición inválida")
            continue
        for campo in CAMPOS_VARIABLE:
            if campo not in v:
                errores.append(f"{donde}: falta {campo}")
        if v.get("tipo") not in TIPOS_VARIABLE:
            errores.append(f"{donde}: tipo {v.get('tipo')!r} desconocido")
        if v.get("temporalidad") not in TEMPORALIDADES:
            errores.append(f"{donde}: temporalidad {v.get('temporalidad')!r} desconocida")
        if v.get("tipo") == "observada":
            if "operacion" in v:
                errores.append(f"{donde}: una variable observada no lleva operación")
            f = v.get("fuente")
            if f != "no_disponible" and f not in fuentes and f != "PENDIENTE":
                errores.append(f"{donde}: fuente {f!r} no declarada en fuentes")
            deps[nombre] = []
        else:
            op = v.get("operacion")
            if op not in permitidas:
                errores.append(f"{donde}: operación {op!r} fuera de la lista cerrada")
            insumos = v.get("insumos")
            if not insumos:
                errores.append(f"{donde}: una variable {v.get('tipo')} necesita insumos")
            deps[nombre] = _refs(insumos, errores, donde, permitidas)

    for nombre, ind in indicadores.items():
        donde = f"indicadores.{nombre}"
        if nombre in variables:
            errores.append(f"{donde}: el nombre ya existe como variable")
        estado = ind.get("estado")
        if estado == "no_disponible":
            if "operacion" in ind or "insumos" in ind:
                errores.append(f"{donde}: un indicador no_disponible no tiene fórmula implementada")
            deps[nombre] = []
            continue
        if "referencia" in ind:
            deps[nombre] = _refs([ind["referencia"]], errores, donde, permitidas)
            continue
        op = ind.get("operacion")
        if op not in permitidas:
            errores.append(f"{donde}: operación {op!r} fuera de la lista cerrada")
        deps[nombre] = _refs(ind.get("insumos"), errores, donde, permitidas)

    conocidos = set(deps)
    for nombre, ds in deps.items():
        for d in ds:
            if d not in conocidos:
                errores.append(f"{nombre}: insumo {d!r} no definido")

    # Ciclos (DFS con colores).
    color: dict[str, int] = {}

    def visitar(n: str, camino: list[str]) -> None:
        color[n] = 1
        for d in deps.get(n, []):
            if d not in deps:
                continue
            if color.get(d) == 1:
                errores.append("ciclo: " + " -> ".join(camino + [n, d]))
            elif color.get(d) is None:
                visitar(d, camino + [n])
        color[n] = 2

    for n in deps:
        if color.get(n) is None:
            visitar(n, [])

    # Ningún `calculable` depende (transitivamente) de algo no disponible.
    def no_disponible(n: str, vistos: set[str]) -> str | None:
        if n in vistos or n not in deps:
            return None
        vistos.add(n)
        if n in variables and variables[n].get("fuente") == "no_disponible":
            return n
        if n in indicadores and indicadores[n].get("estado") == "no_disponible":
            return n
        for d in deps[n]:
            hallado = no_disponible(d, vistos)
            if hallado:
                return hallado
        return None

    for nombre, ind in indicadores.items():
        if ind.get("estado") == "calculable":
            causa = no_disponible(nombre, set())
            if causa:
                errores.append(f"indicadores.{nombre}: es calculable pero depende de {causa}, no disponible")

    return errores


def exigir_valido(c: dict) -> dict:
    errores = validar(c)
    if errores:
        raise ContratoInvalido(errores)
    return c
