"""C4 — fuentes congeladas: hashes, manifiesto, contrato y correspondencia de ramas."""
import csv
import importlib.util
import json
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
DIR = ROOT / "data" / "congelado"

spec = importlib.util.spec_from_file_location("congelar_fuentes", ROOT / "scripts" / "congelar_fuentes.py")
cf = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cf)

CONTRATO = yaml.safe_load((ROOT / "spec" / "cuenta_referencia_2024T1.yaml").read_text(encoding="utf-8"))
MANIFIESTO = json.loads((DIR / "manifest.json").read_text(encoding="utf-8"))["fuentes"]
CORR = json.loads((DIR / "correspondencia_ramas_323_1.json").read_text(encoding="utf-8"))
VARS = ["VAB", "RTA", "IMB", "OINS", "EBE"]


def test_c4_archivos_coinciden_con_el_manifiesto():
    assert cf.verificar() == []


def test_c4_hashes_fijados_por_fichas():
    assert MANIFIESTO["cgi_imo"]["sha256"] == cf.FUENTES["cgi_imo"]["sha256_ficha"]          # ficha Q3
    assert MANIFIESTO["produccion"]["sha256"] == cf.FUENTES["produccion"]["sha256_ficha"]    # ficha VBP


def test_c4_contrato_usa_los_hashes_del_manifiesto():
    f = CONTRATO["fuentes"]
    assert f["cgi_imo"]["sha256"] == MANIFIESTO["cgi_imo"]["sha256"]
    assert f["produccion"]["sha256"] == MANIFIESTO["produccion"]["sha256"]
    assert f["crosscheck_api"]["archivos"]["serie_323_1"]["sha256"] == MANIFIESTO["crosscheck_api_323_1"]["sha256"]
    assert f["crosscheck_api"]["archivos"]["serie_53_1"]["sha256"] == MANIFIESTO["crosscheck_api_53_1"]["sha256"]


def _pendientes(nodo, ruta=""):
    if isinstance(nodo, dict):
        for k, v in nodo.items():
            yield from _pendientes(v, f"{ruta}.{k}" if ruta else k)
    elif isinstance(nodo, list):
        for i, v in enumerate(nodo):
            yield from _pendientes(v, f"{ruta}[{i}]")
    elif nodo == "PENDIENTE":
        yield ruta


def test_c4_contrato_sin_pendientes():
    # Invertido por las fichas IPN y TOL (aprobadas 2026-12-15): antes quedaban la fuente de PIB_PM/IPN y dos tolerancias.
    assert sorted(_pendientes(CONTRATO)) == []


def test_ipn_oferta_demanda_fijado_por_ficha():
    assert MANIFIESTO["oferta_demanda"]["sha256"] == cf.FUENTES["oferta_demanda"]["sha256_ficha"]          # ficha IPN
    assert CONTRATO["fuentes"]["oferta_demanda"]["sha256"] == MANIFIESTO["oferta_demanda"]["sha256"]


def _cuadro12():
    import xlrd
    s = xlrd.open_workbook(str(DIR / "sh_oferta_demanda_09_26.xls")).sheet_by_name("cuadro 12")
    filas = {}
    for r in range(s.nrows):
        codigo, etiqueta = str(s.cell_value(r, 0)).strip(), str(s.cell_value(r, 1)).strip()
        filas.setdefault(codigo, r)
        filas.setdefault(etiqueta, r)
    anios, trims, cols, anio = s.row_values(3), s.row_values(4), {}, None
    for j in range(2, s.ncols):
        if str(anios[j]).strip():
            anio = int(str(anios[j]).strip()[:4])
        if "trimestre" in str(trims[j]):
            cols[f"{anio}-{(int(str(trims[j])[0]) - 1) * 3 + 1:02d}-01"] = j
    return s, filas, cols


def test_ipn_cuadro12_misma_edicion_y_pib_cierra():
    s, filas, cols = _cuadro12()
    u = {v: CONTRATO["variables"][v]["ubicacion"] for v in ("PIB_PM", "IPN_netos_subsidios", "IPN_IVA", "IPN_importaciones")}
    r_pib = filas[u["PIB_PM"]["fila"]]
    r_ipn = [filas[u[v]["codigo"]] for v in ("IPN_netos_subsidios", "IPN_IVA", "IPN_importaciones")]
    r_vab = filas["Valor agregado bruto a precios básicos"]
    filas_csv = {r["indice_tiempo"]: r for r in csv.DictReader((DIR / CORR["fuente"]).open(encoding="utf-8"))}
    for fecha, r in filas_csv.items():
        j = cols[fecha]
        vab = s.cell_value(r_vab, j)
        assert abs(vab - float(r[CORR["total"]["VAB"]])) <= 1e-9 * vab, fecha          # misma edición que el CSV
        ipn = sum(s.cell_value(x, j) for x in r_ipn)
        assert abs(s.cell_value(r_pib, j) - vab - ipn) <= 1, fecha                     # tolerancia TOL: 1 millón


def test_horas_y_puestos_desde_serie_cgi_por_q4():
    # Invertido por la ficha Q4 (aprobada 2026-12-15): antes PA/PNA/HA/HNA eran no_disponible.
    v = CONTRATO["variables"]
    for x in ("PA_reg", "PA_noreg", "PNA", "HA_reg", "HA_noreg", "HNA", "RTA_mo", "IMB_mo"):
        assert v[x]["fuente"] == "cgi_insumo_mano_obra", x
    assert v["IMB_trabajo"]["insumos"] == ["RTA_mo", "HA", "HNA", "IMB_mo"]        # mismo archivo (C5 exige misma versión)
    assert MANIFIESTO["cgi_insumo_mano_obra"]["sha256"] == cf.FUENTES["cgi_insumo_mano_obra"]["sha256_ficha"]
    assert CONTRATO["ramas"]["aperturas"]["estado"] == "disponible"                 # ficha MN2


def test_c4_correspondencia_cubre_las_17_ramas():
    assert list(CORR["ramas"]) == [*"ABCDEFGHIJKLMNOP", "sin_distribuir"]
    assert all(sorted(cols) == sorted(VARS) for cols in CORR["ramas"].values())


@pytest.mark.parametrize("var", VARS)
def test_c4_suma_de_ramas_igual_al_total_en_todos_los_trimestres(var):
    filas = list(csv.DictReader((DIR / CORR["fuente"]).open(encoding="utf-8")))
    assert len(filas) == 42
    for r in filas:
        suma = sum(float(r[cols[var]]) for cols in CORR["ramas"].values())
        total = float(r[CORR["total"][var]])
        assert abs(suma - total) <= 1e-6 * abs(total), (var, r["indice_tiempo"])


def test_pm_precios_mercado_cierra_en_base_anual_2024():
    # Ficha PM: PIB_PM_2024 = VAB_P_2024 + IPN_2024 (columna «Total» 2024 del cuadro 12), tolerancia TOL = 1 millón
    import sys
    sys.path.insert(0, str(ROOT))
    from python.cuenta import convencional
    s, filas, _ = _cuadro12()
    anios, trims = s.row_values(3), s.row_values(4)
    anio, j_total = None, None
    for j in range(2, s.ncols):
        if str(anios[j]).strip():
            anio = int(str(anios[j]).strip()[:4])
        if anio == 2024 and str(trims[j]).strip() == "Total":
            j_total = j
    v = CONTRATO["variables"]
    pib = s.cell_value(filas[v["PIB_PM_2024"]["ubicacion"]["fila"]], j_total)
    ipn = sum(s.cell_value(filas[v[x]["ubicacion"]["codigo"]], j_total)
              for x in ("IPN_netos_subsidios_2024", "IPN_IVA_2024", "IPN_importaciones_2024"))
    vab_p = float(convencional.trimestre("2024-T1").valores["VAB_P"][None].monto)
    assert abs(pib - (vab_p + ipn)) <= CONTRATO["controles"]["precios_mercado"]["tolerancia"]["valor"]


def test_ef_entre_fuentes_cierra_en_base_anual_2024():
    # Ficha EF: VAB_P 2024 = promedio de los cuatro trimestres 2024 del VAB de la CGI (tolerancia TOL), total y por rama.
    import sys
    sys.path.insert(0, str(ROOT))
    import xlrd
    ctrl = CONTRATO["controles"]["entre_fuentes"]
    assert ctrl["base"] == "anual_2024" and ctrl["agregacion_temporal"] == {"VAB": "promedio_trimestres_2024"}
    tol = ctrl["tolerancia"]["valor"]
    filas = [r for r in csv.DictReader((DIR / CORR["fuente"]).open(encoding="utf-8")) if r["indice_tiempo"].startswith("2024-")]
    assert len(filas) == 4
    promedio_total = sum(float(r[CORR["total"]["VAB"]]) for r in filas) / 4
    c4 = xlrd.open_workbook(str(DIR / "sh_VBP_VAB_09_26.xls")).sheet_by_name("Cuadro 4")
    j = next(j for j, v in enumerate(c4.row_values(3)) if str(v).strip()[:4] == "2024") + 4      # columna «Total» 2024
    assert str(c4.cell_value(4, j)).strip() == "Total"
    assert abs(c4.cell_value(6, j) - promedio_total) <= tol
