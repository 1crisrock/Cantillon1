"""Capa de producción: VBP, VAB y consumo intermedio (CI) anuales.

Ficha VBP (propuesta, 2026-12-14): el VBP solo se publica anual, así que la capa
de producción se calcula en **base anual 2024** y se rotula como tal. Nunca se
combina un VBP anual con un VAB trimestral (regla 5).

Fuente: `data/congelado/sh_VBP_VAB_09_26.xls` (INDEC, edición sep-2026).
  - Cuadro 2: VBP a precios básicos, anual, millones de pesos corrientes.
  - Cuadro 4: VAB a precios básicos, trimestral anualizado; «Total» = promedio.
"""
from __future__ import annotations

import hashlib
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
XLS_PATH = ROOT / "data" / "congelado" / "sh_VBP_VAB_09_26.xls"
XLS_SHA256 = "6c9677e2f8b953648a9b2a2f3377c8e440d9921cb262fbd5d53877dd36a2a396"

# Único año habilitado por la ficha VBP. Ampliarlo requiere otra decisión (Q9).
ANIO_BASE = 2024
ESTADO_DATOS = {2024: "provisorio", 2025: "preliminar"}  # 2004–2023: definitivo

ROTULO = "base anual 2024 (VBP solo anual, INDEC)"


class ProduccionNoDisponible(Exception):
    pass


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def _year_cols(sheet, year: int) -> list[int]:
    hdr = sheet.row_values(3)
    # Los encabezados pueden ser 2023.0 o textos como «2024 (1)».
    starts = [j for j, v in enumerate(hdr) if str(v).strip()[:4] == str(year)]
    if not starts:
        raise ProduccionNoDisponible(f"{sheet.name}: no hay columna para {year}")
    return starts


def _total_row(sheet) -> int:
    # Fila 6: total de la economía (VBP o VAB a precios básicos).
    label = str(sheet.cell_value(6, 0)).lower()
    if "precios b" not in label:
        raise ProduccionNoDisponible(f"{sheet.name}: fila de total inesperada ({label!r})")
    return 6


@lru_cache(maxsize=None)
def produccion_anual(year: int = ANIO_BASE, path: str | None = None) -> dict:
    """VBP, VAB y CI = VBP − VAB del total de la economía, en millones de pesos corrientes."""
    if year != ANIO_BASE:
        raise ProduccionNoDisponible(f"solo {ANIO_BASE} está habilitado (ficha VBP)")
    p = Path(path) if path else XLS_PATH
    if not p.exists():
        raise ProduccionNoDisponible(f"falta el archivo congelado {p}")
    if path is None and _sha256(p) != XLS_SHA256:
        raise ProduccionNoDisponible("el SHA-256 del xls congelado no coincide con el manifiesto")

    import xlrd

    book = xlrd.open_workbook(str(p))
    c2, c4 = book.sheet_by_name("Cuadro 2"), book.sheet_by_name("Cuadro 4")
    vbp = float(c2.cell_value(_total_row(c2), _year_cols(c2, year)[0]))
    # Cuadro 4: 4 trimestres + «Total» (promedio de valores anualizados = valor anual).
    j = _year_cols(c4, year)[0]
    if str(c4.cell_value(4, j + 4)).strip().lower() != "total":
        raise ProduccionNoDisponible("Cuadro 4: no se encontró la columna «Total»")
    vab = float(c4.cell_value(_total_row(c4), j + 4))
    vab_trimestres = [float(c4.cell_value(_total_row(c4), j + k)) for k in range(4)]

    return {
        "year": year,
        "VBP": vbp,
        "VAB": vab,
        "CI": vbp - vab,
        "VAB_trimestres_anualizados": vab_trimestres,
        "estado": ESTADO_DATOS.get(year, "definitivo"),
        "unidad": "millones de pesos corrientes",
        "rotulo": ROTULO,
        "fuente": f"INDEC sh_VBP_VAB_09_26.xls (Cuadros 2 y 4), sha256 {XLS_SHA256[:8]}…",
    }
