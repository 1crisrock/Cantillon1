"""Fuentes de 2023 para el Hito B (ficha PC): congeladas y coherentes con las que ya usa la cuenta."""
import csv
import io
import json
import zipfile
from pathlib import Path

import pytest
import xlrd

DIR = Path(__file__).resolve().parents[2] / "data" / "congelado"
MANIFIESTO = json.loads((DIR / "manifest.json").read_text(encoding="utf-8"))["fuentes"]
CORR = json.loads((DIR / "correspondencia_ramas_323_1.json").read_text(encoding="utf-8"))
TOLERANCIA = 1  # millón de pesos, como la ficha TOL


def _cou(etiqueta: str) -> float:
    hoja = xlrd.open_workbook(str(DIR / MANIFIESTO["cou_2023"]["archivo"])).sheet_by_name("Mat_Ut_pc_2023")
    fila = [r for r in range(hoja.nrows) if str(hoja.cell_value(r, 1)).strip() == etiqueta]
    assert len(fila) == 1, etiqueta
    fin = [str(x).strip() for x in hoja.row_values(4)].index("UI")          # las ramas terminan donde empieza UI
    return sum(float(hoja.cell_value(fila[0], j)) for j in range(2, fin))


def test_cou_2023_mismo_valor_agregado_que_la_cgi():
    filas = [r for r in csv.DictReader((DIR / CORR["fuente"]).open(encoding="utf-8")) if r["indice_tiempo"].startswith("2023-")]
    assert len(filas) == 4
    cgi = sum(float(r[CORR["total"]["VAB"]]) for r in filas) / 4            # anualizado: promedio, no suma
    assert abs(_cou("VAB") - cgi) <= TOLERANCIA


def test_cou_2023_mismo_vbp_que_la_serie_anual():
    hoja = xlrd.open_workbook(str(DIR / MANIFIESTO["produccion"]["archivo"])).sheet_by_name("Cuadro 2")
    j = [str(x).strip()[:4] for x in hoja.row_values(3)].index("2023")
    assert abs(_cou("VBP") - hoja.cell_value(6, j)) <= TOLERANCIA


@pytest.mark.parametrize("t", [1, 2, 3, 4])
def test_eph_2023_es_del_trimestre_y_trae_las_columnas_de_d2b(t):
    with zipfile.ZipFile(DIR / MANIFIESTO[f"eph_2023_t{t}"]["archivo"]) as z:
        nombre = [n for n in z.namelist() if n.lower().endswith(f"usu_individual_t{t}23.txt")]
        assert len(nombre) == 1
        with z.open(nombre[0]) as f:
            fila = next(csv.DictReader(io.TextIOWrapper(f, encoding="latin-1"), delimiter=";"))
    assert (fila["ANO4"], fila["TRIMESTRE"]) == ("2023", str(t))
    assert {"ESTADO", "CAT_OCUP", "PP04A", "PP04B_COD", "PP04D_COD", "P21", "PONDIIO"} <= set(fila)


def test_stock_de_capital_es_el_pdf():
    assert (DIR / MANIFIESTO["stock_capital"]["archivo"]).read_bytes()[:5] == b"%PDF-"
