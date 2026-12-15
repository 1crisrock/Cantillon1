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


def test_c4_solo_quedan_pendientes_conocidos():
    # PIB_PM e IPN: sh_VBP_VAB no los trae (falta fuente). Tolerancias: no delegables (AGENTS.md).
    assert sorted(_pendientes(CONTRATO)) == sorted([
        "variables.PIB_PM.fuente", "variables.IPN.fuente",
        "controles.entre_fuentes.tolerancia.valor", "controles.precios_mercado.tolerancia.valor",
    ])


def test_c4_horas_y_puestos_no_disponibles_por_q4():
    for v in ("PA", "PNA", "HA", "HNA"):
        assert CONTRATO["variables"][v]["fuente"] == "no_disponible"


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
