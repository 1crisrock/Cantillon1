"""Lectura de las variables observadas del contrato desde las fuentes congeladas (C6).

Cada lector devuelve `Valor` por rama y para el total (`rama=None`). Las ubicaciones salen de las tablas de
correspondencia de `data/congelado/`: nada se infiere. Un dato que no está es `no_disponible`, nunca 0.
"""
from __future__ import annotations

import csv
import io
import json
from functools import lru_cache

from .fuentes import RAIZ, FuenteError, FuenteVerificada
from .tipos import Estado, Periodo, Valor, desde_celda

TOTAL = None                     # rama de un valor del total de la economía
CONGELADO = RAIZ / "data" / "congelado"


@lru_cache(maxsize=None)
def correspondencia(nombre: str) -> dict:
    return json.loads((CONGELADO / nombre).read_text(encoding="utf-8"))


@lru_cache(maxsize=None)
def _libro(ruta: str):
    import xlrd
    return xlrd.open_workbook(ruta)


@lru_cache(maxsize=None)
def _csv(ruta: str) -> dict[Periodo, dict]:
    with open(ruta, "rb") as f:
        lector = csv.DictReader(io.StringIO(f.read().decode("utf-8-sig")))
        return {Periodo.desde_indice_tiempo(fila["indice_tiempo"]): fila for fila in lector}


def trimestres_cgi(fuente: FuenteVerificada) -> list[Periodo]:
    """Trimestres que trae la CGI congelada, en orden."""
    return sorted(_csv(str(fuente.ruta)), key=lambda p: (p.anio, p.trimestre))


def _columnas(hoja, fila_anio: int, fila_trimestre: int, desde: int) -> dict[tuple[int, str], int]:
    """{(2024, 'T1'): j, …, (2024, 'Total'): j} a partir de los dos renglones de encabezado."""
    cols: dict[tuple[int, str], int] = {}
    anio = None
    for j in range(desde, hoja.ncols):
        a = str(hoja.cell_value(fila_anio, j)).strip()
        if a:
            anio = int(a[:4])
        t = str(hoja.cell_value(fila_trimestre, j)).strip()
        if "trimestre" in t:
            cols[(anio, f"T{t[0]}")] = j
        elif t == "Total":
            cols[(anio, "Total")] = j
    return cols


def _fila_unica(hoja, columna: int, texto: str, *, prefijo: bool = False) -> int:
    filas = [r for r in range(hoja.nrows)
             if (v := str(hoja.cell_value(r, columna)).strip()) == texto or (prefijo and v.startswith(texto))]
    if len(filas) != 1:
        raise FuenteError(f"{hoja.name}: la etiqueta {texto!r} aparece {len(filas)} veces, se esperaba 1")
    return filas[0]


class Lector:
    def __init__(self, contrato: dict, fuentes: dict[str, FuenteVerificada], periodo: Periodo):
        self.c, self.fuentes, self.periodo = contrato, fuentes, periodo
        self.marca = contrato["no_corresponde"]["marca"]
        self.ramas = list(contrato["ramas"]["conjunto"])
        self.aperturas = [a for par in ("M", "N") for a in contrato["ramas"]["aperturas"][par]]

    def leer(self, nombre: str, v: dict) -> dict[str | None, Valor]:
        lectores = {"cgi_imo": self._cgi_csv, "cgi_insumo_mano_obra": self._serie_cgi,
                    "produccion": self._produccion, "oferta_demanda": self._oferta_demanda}
        fuente = v["fuente"]
        if fuente not in lectores:
            raise FuenteError(f"variables.{nombre}: no hay lector para la fuente {fuente!r}")
        return lectores[fuente](nombre, v)

    def _valor(self, v: dict, celda, rama: str | None) -> Valor:
        return desde_celda(celda, self.marca, unidad=v["unidad"], temporalidad=v["temporalidad"],
                           version_fuente=self.fuentes[v["fuente"]].version, rama=rama)

    def _falta(self, v: dict, rama: str | None, motivo: str) -> Valor:
        return Valor(None, v["unidad"], v["temporalidad"], Estado.NO_DISPONIBLE,
                     self.fuentes[v["fuente"]].version, rama, motivo)

    # -- CSV 323.1 -----------------------------------------------------------------------------------
    def _cgi_csv(self, nombre: str, v: dict, periodo: Periodo | None = None) -> dict[str | None, Valor]:
        corr = correspondencia("correspondencia_ramas_323_1.json")
        fila = _csv(str(self.fuentes[v["fuente"]].ruta)).get(periodo or self.periodo)
        if fila is None:
            raise FuenteError(f"la CGI congelada no trae {periodo or self.periodo}")
        out = {r: self._valor(v, fila[corr["ramas"][r][nombre]], r) for r in self.ramas}
        out[TOTAL] = self._valor(v, fila[corr["total"][nombre]], TOTAL)
        return out

    def cgi_trimestres(self, nombre: str, anio: int) -> list[dict[str | None, Valor]]:
        """Los cuatro trimestres de un año, para los controles en base anual (ficha EF)."""
        return [self._cgi_csv(nombre, self.c["variables"][nombre], Periodo(anio, t)) for t in (1, 2, 3, 4)]

    # -- serie_cgi_10_26.xls -------------------------------------------------------------------------
    def _serie_cgi(self, nombre: str, v: dict) -> dict[str | None, Valor]:
        corr = correspondencia("correspondencia_serie_cgi.json")
        clave = nombre.removesuffix("_mo")
        hoja = _libro(str(self.fuentes[v["fuente"]].ruta)).sheet_by_name(corr["hojas"][clave])
        if corr["unidades"][clave] != v["unidad"]:
            raise FuenteError(f"variables.{nombre}: el contrato dice {v['unidad']}, la hoja está en {corr['unidades'][clave]}")
        cols = _columnas(hoja, corr["fila_encabezado_anio"], corr["fila_encabezado_trimestre"], 2)
        j = cols.get((self.periodo.anio, f"T{self.periodo.trimestre}"))
        if j is None:
            raise FuenteError(f"{hoja.name}: no trae {self.periodo}")
        filas: dict[str | None, int] = {r: _fila_unica(hoja, 0, corr["ramas"][r]["codigo"]) for r in corr["ramas"]}
        filas.update({a: _fila_unica(hoja, 1, corr["aperturas"][a]["etiqueta"]) for a in self.aperturas})
        filas[TOTAL] = _fila_unica(hoja, 1, corr["total"]["etiqueta"])
        sd = corr["sin_distribuir"]
        if clave in sd["solo_en"]:
            filas["sin_distribuir"] = _fila_unica(hoja, 1, sd["etiqueta_prefijo"], prefijo=True)
        out = {r: self._valor(v, hoja.cell_value(i, j), r) for r, i in filas.items()}
        if "sin_distribuir" not in out:
            out["sin_distribuir"] = self._falta(v, "sin_distribuir", "la fuente no publica «Sin distribuir» para esta variable")
        return out

    # -- sh_VBP_VAB_09_26.xls ------------------------------------------------------------------------
    def _produccion(self, nombre: str, v: dict) -> dict[str | None, Valor]:
        corr = correspondencia("correspondencia_sh_vbp_vab.json")
        hoja = _libro(str(self.fuentes[v["fuente"]].ruta)).sheet_by_name(corr["hojas"][nombre])
        anio = int(v["periodo_fuente"])
        if nombre == "VBP":      # Cuadro 2: una columna por año
            js = [j for j in range(1, hoja.ncols) if str(hoja.cell_value(corr["fila_encabezado_anio"], j)).strip()[:4] == str(anio)]
            if len(js) != 1:
                raise FuenteError(f"{hoja.name}: {len(js)} columnas para {anio}")
            j = js[0]
        else:                    # Cuadro 4: cuatro trimestres y «Total»
            j = _columnas(hoja, corr["fila_encabezado_anio"], corr["fila_encabezado_trimestre"], 1).get((anio, "Total"))
            if j is None:
                raise FuenteError(f"{hoja.name}: sin columna «Total» para {anio}")
        out = {r: self._valor(v, hoja.cell_value(_fila_unica(hoja, 0, et), j), r) for r, et in corr["ramas"].items()}
        out["sin_distribuir"] = self._falta(v, "sin_distribuir", "la fuente no publica «Sin distribuir»")
        out[TOTAL] = self._valor(v, hoja.cell_value(_fila_unica(hoja, 0, corr["total"][nombre]), j), TOTAL)
        return out

    # -- sh_oferta_demanda_09_26.xls, cuadro 12 (solo total) -----------------------------------------
    def _oferta_demanda(self, nombre: str, v: dict) -> dict[str | None, Valor]:
        u = v["ubicacion"]
        hoja = _libro(str(self.fuentes[v["fuente"]].ruta)).sheet_by_name(u["cuadro"])
        fila = _fila_unica(hoja, 0, u["codigo"]) if "codigo" in u else _fila_unica(hoja, 1, u["fila"])
        cols = _columnas(hoja, 3, 4, 2)
        clave = (int(v["periodo_fuente"]), "Total") if v["temporalidad"] == "anual" else (self.periodo.anio, f"T{self.periodo.trimestre}")
        if clave not in cols:
            raise FuenteError(f"{hoja.name}: sin columna para {clave}")
        return {TOTAL: self._valor(v, hoja.cell_value(fila, cols[clave]), TOTAL)}
