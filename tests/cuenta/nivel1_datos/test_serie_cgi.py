"""Fichas Q4 y MN2 · nivel 1 (datos): serie_cgi_10_26.xls contra el CSV 323.1 y su consistencia interna."""
import csv
import json
from pathlib import Path

import pytest
import xlrd

ROOT = Path(__file__).resolve().parents[3]
DIR = ROOT / "data" / "congelado"
CORR = json.loads((DIR / "correspondencia_serie_cgi.json").read_text(encoding="utf-8"))
CORR_CSV = json.loads((DIR / "correspondencia_ramas_323_1.json").read_text(encoding="utf-8"))
LIBRO = xlrd.open_workbook(str(DIR / CORR["fuente"]))
RAMAS = list(CORR["ramas"])
NC = CORR["no_corresponde"]


def _hoja(var):
    s = LIBRO.sheet_by_name(CORR["hojas"][var])
    filas = {}
    for r in range(s.nrows):
        cod, et = str(s.cell_value(r, 0)).strip(), str(s.cell_value(r, 1)).strip()
        if cod in CORR["ramas"]:
            filas[cod] = r
        elif et:
            filas[et] = r
    pref = CORR["sin_distribuir"]["etiqueta_prefijo"]
    sd = [r for k, r in filas.items() if k.startswith(pref)]
    cols, anio = {}, None
    for j in range(2, s.ncols):
        a = str(s.cell_value(CORR["fila_encabezado_anio"], j)).strip()
        if a:
            anio = int(a[:4])
        t = str(s.cell_value(CORR["fila_encabezado_trimestre"], j))
        if "trimestre" in t:
            cols[f"{anio}-{(int(t[0]) - 1) * 3 + 1:02d}-01"] = j
    return s, filas, (sd[0] if sd else None), cols


def _num(x):
    return None if x == NC else x


@pytest.mark.parametrize("var", ["VAB", "RTA", "IMB", "OINS", "EBE"])
def test_misma_edicion_que_el_csv_por_rama(var):
    # Control misma_edicion_cgi (ficha Q4): igualdad exacta; «///» del xls = 0 del CSV.
    s, filas, sd, cols = _hoja(var)
    csv_filas = {r["indice_tiempo"]: r for r in csv.DictReader((DIR / CORR_CSV["fuente"]).open(encoding="utf-8"))}
    assert set(csv_filas) <= set(cols)
    for fecha, r in csv_filas.items():
        for rama in RAMAS + ["sin_distribuir"]:
            fila = sd if rama == "sin_distribuir" else filas[rama]
            x = _num(s.cell_value(fila, cols[fecha]))
            y = float(r[CORR_CSV["ramas"][rama][var]])
            assert (x if x is not None else 0.0) == y, (var, rama, fecha)


@pytest.mark.parametrize("var", list(CORR["hojas"]))
def test_ramas_suman_el_total_y_aperturas_suman_m_n(var):
    s, filas, sd, cols = _hoja(var)
    tot = filas[CORR["total"]["etiqueta"]]
    for fecha, j in cols.items():
        partes = [_num(s.cell_value(filas[r], j)) or 0.0 for r in RAMAS]
        if sd is not None and var in CORR["sin_distribuir"]["solo_en"]:
            partes.append(_num(s.cell_value(sd, j)) or 0.0)
        assert abs(sum(partes) - s.cell_value(tot, j)) <= 1, (var, fecha)
        for ap in ("M", "N"):
            pub, pri = (CORR["aperturas"][f"{ap}_publica"]["etiqueta"], CORR["aperturas"][f"{ap}_privada"]["etiqueta"])
            suma = (_num(s.cell_value(filas[pub], j)) or 0.0) + (_num(s.cell_value(filas[pri], j)) or 0.0)
            assert abs(suma - (_num(s.cell_value(filas[ap], j)) or 0.0)) <= 1, (var, ap, fecha)


def test_puestos_y_horas_por_categoria_suman_el_total():
    for total, partes in (("puestos_total", ("PA_reg", "PA_noreg", "PNA")), ("horas_total", ("HA_reg", "HA_noreg", "HNA"))):
        st, ft, _, ct = _hoja(total)
        hojas = [_hoja(p) for p in partes]
        for fecha, j in ct.items():
            for rama in RAMAS:
                suma = sum(_num(h[0].cell_value(h[1][rama], h[3][fecha])) or 0.0 for h in hojas)
                assert abs(suma - st.cell_value(ft[rama], j)) <= 1e-6 * max(1.0, st.cell_value(ft[rama], j)), (total, rama, fecha)


def test_horas_2024_t1():
    s, filas, _, cols = _hoja("horas_total")
    assert round(s.cell_value(filas[CORR["total"]["etiqueta"]], cols["2024-01-01"])) == 33_385_112
