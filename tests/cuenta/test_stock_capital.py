"""Transcripción del stock de capital (cuadros 9 y 10 del PDF del INDEC): procedencia y sumas publicadas."""
import json
from pathlib import Path

import pytest

DIR = Path(__file__).resolve().parents[2] / "data" / "congelado"
TABLA = json.loads((DIR / "stock_capital_cuadros_9_10.json").read_text(encoding="utf-8"))
FUENTE = json.loads((DIR / "manifest.json").read_text(encoding="utf-8"))["fuentes"]["stock_capital"]
C9 = {f["id"]: f for f in TABLA["cuadro_9"]["filas"]}
C10 = {f["id"]: f["valores"] for f in TABLA["cuadro_10"]["filas"]}
REDONDEO = 1  # millón de pesos: los cuadros publican cada valor redondeado

SUMAS_9 = {
    "total": ("viviendas", "estructuras", "maquinaria"),
    "estructuras": ("edif_privada", "infra_empresas", "infra_gobierno"),
    "maquinaria": ("transporte", "tic", "otra_maquinaria"),
}
APERTURAS_9 = {"viviendas": 3, "edif_privada": 14, "infra_empresas": 10, "infra_gobierno": 5,
               "transporte": 2, "tic": 2, "otra_maquinaria": 5}
SUMAS_10 = {
    "total": ("viviendas", "estructuras", "maquinaria"),
    "estructuras": ("edif_privada", "infra_empresas", "infra_gobierno"),
    "maquinaria": ("maquinaria_nacional", "maquinaria_importada"),
    "maquinaria_nacional": ("transporte_nacional", "otra_nacional"),
    "maquinaria_importada": ("transporte_importado", "otra_importada"),
}


def _columnas(fila):
    return ["total"] if fila["nacional"] is None else ["nacional", "importado", "total"]


def test_sale_del_pdf_congelado():
    assert TABLA["fuente"] == FUENTE["archivo"] and TABLA["fuente_sha256"] == FUENTE["sha256"]


@pytest.mark.parametrize("padre", SUMAS_9)
def test_cuadro_9_totales(padre):
    for c in _columnas(C9[padre]):
        assert abs(C9[padre][c] - sum(C9[h][c] for h in SUMAS_9[padre])) <= REDONDEO, c


@pytest.mark.parametrize("padre", APERTURAS_9)
def test_cuadro_9_aperturas(padre):
    # La maquinaria agropecuaria es «de los cuales» de la rama 29: no se suma otra vez.
    hijos = [k for k in C9 if k.startswith(padre + "_") and k != "otra_maquinaria_29_agropecuaria"]
    assert len(hijos) == APERTURAS_9[padre]
    for c in _columnas(C9[padre]):
        assert abs(C9[padre][c] - sum(C9[h][c] for h in hijos)) <= REDONDEO, c


def test_cuadro_9_nacional_mas_importado():
    con_origen = [f for f in C9.values() if f["nacional"] is not None]
    assert len(con_origen) == 14
    for f in con_origen:
        assert abs(f["total"] - f["nacional"] - f["importado"]) <= REDONDEO, f["id"]
    assert all(C9["otra_maquinaria_29_agropecuaria"][c] <= C9["otra_maquinaria_29"][c] for c in ("nacional", "importado", "total"))


@pytest.mark.parametrize("padre", SUMAS_10)
def test_cuadro_10_cierra_todos_los_anios(padre):
    assert list(C10[padre]) == [str(a) for a in range(2004, 2026)]
    for anio, v in C10[padre].items():
        assert abs(v - sum(C10[h][anio] for h in SUMAS_10[padre])) <= REDONDEO, anio


def test_las_dos_tablas_no_se_mezclan():
    # Una está a precios corrientes de 2024 y la otra a precios de 2004.
    assert TABLA["cuadro_9"]["precios"] == "corrientes" and TABLA["cuadro_10"]["precios"] == "constantes_2004"
