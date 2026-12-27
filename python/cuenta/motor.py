"""Motor de la cuenta de referencia (C6): ejecuta el contrato, sin fórmulas propias.

VALIDADO para 2024-T1 contra la planilla de referencia de Pablo (ficha VAL, IMD-7). Todavía no está conectado: ningún módulo de la app
lo importa (lo controla un test) y publicar sus resultados es otra tarea. No alcanza a c, v y s de 2023 (`marxista.py`).

Orden: contrato válido → fuentes con su SHA-256 → variables observadas → controles → derivadas → D1a → indicadores.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
from decimal import Decimal

from . import controles as ctl
from . import contrato as contrato_mod
from . import d1a, fuentes, indicadores
from .lector import TOTAL, Lector
from .operaciones import OPERACIONES
from .tipos import Estado, Periodo, Valor
from .traza import Traza

VALIDACION = {"estado": "validado", "periodo": "2024-T1", "motivo": "coincide con la planilla de referencia (ficha VAL, IMD-7)"}
ALPHAS = (Decimal("0"), Decimal("0.5"), Decimal("1"))
# El contrato no fija tolerancia para `agregacion`. Se usa la de test_c4 (1e-6 relativo). A CONFIRMAR por Pablo y Cristian.
TOLERANCIA_AGREGACION = {"tipo": "relativa_pct", "valor": "0.0001"}


class DefinicionError(ValueError):
    """El contrato viola una regla económica (nivel de prueba 3)."""


@dataclass
class Cuenta:
    periodo: str
    valores: dict[str, dict[str | None, Valor]]
    controles: dict[str, ctl.Resultado]
    indicadores: dict[str, dict]
    traza: Traza
    validacion: dict


def _refs(definicion: dict) -> set[str]:
    return ctl.insumos_de(definicion)


def orden_topologico(defs: dict[str, dict]) -> list[str]:
    """Cada nombre después de sus insumos. El validador ya descartó ciclos."""
    orden: list[str] = []

    def visitar(n: str) -> None:
        if n in orden or n not in defs:
            return
        for d in sorted(_refs(defs[n])):
            visitar(d)
        orden.append(n)
    for n in defs:
        visitar(n)
    return orden


class Motor:
    def __init__(self, contrato: dict | None = None, periodo: str | None = None, alphas=ALPHAS):
        self.c = contrato_mod.exigir_valido(contrato if contrato is not None else contrato_mod.cargar())
        errores = ctl.errores_de_definicion(self.c)
        if errores:
            raise DefinicionError("; ".join(errores))
        self.periodo = Periodo.parse(periodo or str(self.c["periodo"]))
        self.alphas = tuple(Decimal(str(a)) for a in alphas)
        self.fuentes = fuentes.verificar_todas(self.c)
        self.lector = Lector(self.c, self.fuentes, self.periodo)
        self.traza = Traza()
        self.valores: dict[str, dict[str | None, Valor]] = {}
        self.controles: dict[str, ctl.Resultado] = {}
        self.cobertura: d1a.Cobertura | None = None
        self.ramas = list(self.c["ramas"]["conjunto"])
        self.aperturas = {k: v for k, v in self.c["ramas"]["aperturas"].items() if isinstance(v, list)}

    # -- alcance (ficha Q9) --------------------------------------------------------------------------
    def _fuera_de_alcance(self, v: dict) -> bool:
        """Fuera de 2024-T1 solo corre la capa convencional: ni decisiones ni base anual 2024."""
        dentro = str(self.periodo) in self.c["alcance"]["capas_con_decision"]
        return not dentro and ("decision" in v or v["temporalidad"] == "anual")

    def _vacia(self, v: dict, motivo: str, estado: Estado = Estado.NO_DISPONIBLE) -> dict[str | None, Valor]:
        ramas = {"total": [TOTAL], "rama": self.ramas + [TOTAL]}.get(v["ambito"], self.ramas + [TOTAL])
        return {r: Valor(None, v["unidad"], v["temporalidad"], estado, None, r, motivo) for r in ramas}

    # -- evaluación ----------------------------------------------------------------------------------
    def _aplicar(self, nombre: str, operacion: str, insumos: list, rama: str | None) -> Valor:
        """Aplica una operación de la lista cerrada a una rama; admite {op: [...]} anidado."""
        pares = []
        for x in insumos:
            if isinstance(x, str):
                pares.append((x, self.valores[x][rama]))
            else:
                (op, sub), = x.items()
                pares.append((f"{op}({', '.join(sub)})", self._aplicar(nombre, op, sub, rama)))
        return self.traza.anotar(nombre, OPERACIONES[operacion](*(v for _, v in pares)), operacion, pares)

    def _derivada(self, nombre: str, v: dict) -> dict[str | None, Valor]:
        req = v.get("requiere_control")
        if req and not self.controles[req].ok:
            out = self._vacia(v, f"control {req} no cumplido", Estado.BLOQUEADO)
            for x in out.values():
                self.traza.anotar(nombre, x, v["operacion"], control=req)
            return out
        comunes = set.intersection(*(set(self.valores[x]) for x in v["insumos"]))
        return {r: self._aplicar(nombre, v["operacion"], v["insumos"], r) for r in sorted(comunes, key=lambda r: (r is None, r or ""))}

    def _controles(self) -> None:
        """Controles de la capa convencional. Los que usan la base anual 2024 corren solo dentro del alcance."""
        cc, val = self.c["controles"], self.valores
        ramas = self.ramas + [TOTAL]

        izq, der = cc["carga_cgi"]["igual"]
        self._control("carga_cgi", [([val[izq][r]], [val[x][r] for x in der["suma"]]) for r in ramas])
        self._control("misma_edicion_cgi", [([val[a][r]], [val[b][r]]) for a, b in cc["misma_edicion_cgi"]["igual"] for r in ramas])

        madres = [v for v, d in self.c["variables"].items()
                  if d["tipo"] == "observada" and d["ambito"] == "rama_y_total" and not self._fuera_de_alcance(d)]
        pares = []
        for x in madres:
            partes = [val[x][r] for r in self.ramas if val[x][r].ok]
            faltan = [r for r in self.ramas if not val[x][r].ok and r != "sin_distribuir"]
            pares.append(([replace(p, rama=None) for p in partes] if not faltan else [val[x][faltan[0]]], [val[x][TOTAL]]))
            for madre, subs in self.aperturas.items():
                if subs[0] in val[x]:
                    pares.append(([replace(val[x][s], rama=madre) for s in subs], [val[x][madre]]))
        self._control("agregacion", pares, TOLERANCIA_AGREGACION)

        if str(self.periodo) in self.c["alcance"]["capas_con_decision"]:
            trimestres = self.lector.cgi_trimestres("VAB", 2024)
            con_dato = [r for r in ramas if r != "sin_distribuir"]
            self._control("entre_fuentes", [([val["VAB_P"][r]], [ctl.promedio_anual(trimestres, r)]) for r in con_dato])
            pib, suma_ = cc["precios_mercado"]["igual"]
            self._control("precios_mercado", [([val[pib][TOTAL]], [val[x][TOTAL] for x in suma_["suma"]])])
        self.controles["cobertura"] = self._control_cobertura()

    def _control(self, nombre: str, pares, tolerancia: dict | None = None) -> None:
        self.controles[nombre] = ctl.comparar(nombre, pares, tolerancia or self.c["controles"][nombre]["tolerancia"])

    def _control_cobertura(self) -> ctl.Resultado:
        """Toda rama del conjunto tiene código y correspondencia explícita en cada fuente."""
        from .lector import correspondencia
        errores = []
        csv_, xls = correspondencia("correspondencia_ramas_323_1.json"), correspondencia("correspondencia_serie_cgi.json")
        prod = correspondencia("correspondencia_sh_vbp_vab.json")
        for r in self.ramas:
            if r not in csv_["ramas"]:
                errores.append(f"{r}: sin columna en el CSV 323.1")
            if r != "sin_distribuir" and (r not in xls["ramas"] or r not in prod["ramas"]):
                errores.append(f"{r}: sin fila en los cuadros por rama")
        return ctl.Resultado("cobertura", not errores, errores=errores)

    def correr(self) -> Cuenta:
        variables = self.c["variables"]
        orden = orden_topologico(variables)
        observadas = [n for n in orden if variables[n]["tipo"] == "observada"]
        derivadas = [n for n in orden if variables[n]["tipo"] == "derivada"]
        for n in observadas:
            v = variables[n]
            leidos = self._vacia(v, f"fuera de alcance para {self.periodo} (ficha Q9)") if self._fuera_de_alcance(v) else self.lector.leer(n, v)
            self.valores[n] = {r: self.traza.anotar(n, x, "lectura") for r, x in leidos.items()}

        # `precios_mercado` usa una derivada (IPN_2024): primero las que no dependen de un control.
        for n in [n for n in derivadas if "requiere_control" not in variables[n]]:
            self.valores[n] = self._calcular(n)
        self._controles()
        for n in [n for n in derivadas if "requiere_control" in variables[n]]:
            self.valores[n] = self._calcular(n)

        n, v = "IMB_trabajo", variables["IMB_trabajo"]
        if self._fuera_de_alcance(v):
            self.valores[n] = {r: self.traza.anotar(n, x, v["operacion"]) for r, x in self._vacia(v, f"fuera de alcance para {self.periodo} (ficha Q9)").items()}
        else:
            self.valores[n], self.cobertura = d1a.imb_trabajo(
                *(self.valores[x] for x in v["insumos"]), self.valores["VAB_mo"], self.ramas, self.aperturas, self.traza)

        ind = self._indicadores()
        errores = ctl.errores_de_resultado(ind)
        if errores:
            raise DefinicionError("; ".join(errores))
        return Cuenta(str(self.periodo), self.valores, self.controles, ind, self.traza, VALIDACION)

    def _calcular(self, n: str) -> dict[str | None, Valor]:
        v = self.c["variables"][n]
        if self._fuera_de_alcance(v):
            return {r: self.traza.anotar(n, x, v["operacion"]) for r, x in self._vacia(v, f"fuera de alcance para {self.periodo} (ficha Q9)").items()}
        return self._derivada(n, v)

    def _indicadores(self) -> dict[str, dict]:
        out: dict[str, dict] = {}
        variables = self.c["variables"]
        for n, d in self.c["indicadores"].items():
            if d["estado"] == "no_disponible":
                out[n] = {"valor": None, "estado": "no_disponible", "requiere": d["requiere"]}
            elif "referencia" in d:
                out[n] = indicadores.salida(self.valores[d["referencia"]][TOTAL], d["estado"])
            elif "IMB_trabajo" in _refs(d):
                v = self._total_ajustado(n, d)
                out[n] = indicadores.salida_d1a(v, d["estado"], self.cobertura) if self.cobertura else indicadores.salida(v, d["estado"])
            else:
                out[n] = indicadores.salida(self._aplicar(n, d["operacion"], d["insumos"], TOTAL), d["estado"])
        rta, imb, vab = (self.valores[x][TOTAL] for x in ("RTA_mo", "IMB_mo", "VAB_mo"))
        if not self._fuera_de_alcance(variables["IMB_trabajo"]):
            out["participacion_laboral_alpha"] = {
                "estado": "escenario", "tipo": "sensibilidad",
                "escenarios": {str(a): indicadores.salida(self.traza.anotar(
                    f"participacion_laboral_alpha[{a}]", indicadores.participacion_con_alpha(rta, imb, vab, a), "cociente",
                    [("RTA_mo", rta), ("IMB_mo", imb), ("VAB_mo", vab)], alpha=str(a)), "escenario") for a in self.alphas}}
        return out

    def _total_ajustado(self, n: str, d: dict) -> Valor:
        if self.cobertura is None:
            return self.traza.anotar(n, Valor(None, "ratio", "anualizado", Estado.NO_DISPONIBLE, None, TOTAL,
                                              f"fuera de alcance para {self.periodo} (ficha Q9)"), d["operacion"])
        return self._aplicar(n, d["operacion"], d["insumos"], TOTAL)


def evaluar(contrato: dict | None = None, periodo: str | None = None, alphas=ALPHAS) -> Cuenta:
    return Motor(contrato, periodo, alphas).correr()
