"""El motor de 2024-T1 contra la planilla de referencia de Pablo (IMD-7), con las tolerancias de la ficha COB.

La planilla la subió Cristian y no se edita: si algo no coincide, se corrige el código o se pide una versión nueva a Pablo.
Límite: se armó mirando el repo y cruzando con Gemini. Confirma las cuentas; no es una lectura del todo independiente.

No se comparan: la columna `IMB_mo` por rama (un prorrateo por horas que el método no usa; la `IMB_mo` del motor es la columna `IBM`)
ni el estado de los resultados (la planilla dice `ok`; el motor sigue la ficha Q8, `parcial`).
"""
import hashlib
from decimal import Decimal
from pathlib import Path

import openpyxl
import pytest

from python.cuenta import convencional, motor

PLANILLA = Path(__file__).resolve().parents[1] / "referencia" / "Planilla_de_referencia_2024-T1_borrador_v2.xlsx"
SHA256 = "95a0c8af0743665e485f5f27e45f9f514f7f82e212dfd9570136bc8249a6b222"
TOL_MONTO, TOL_COCIENTE = Decimal(1), Decimal("0.000001")        # ficha COB, fijadas antes de comparar

LIBRO = openpyxl.load_workbook(PLANILLA, data_only=True)
CUENTA = motor.evaluar()


def _filas(hoja: str) -> dict[str, dict]:
    encabezado, *filas = LIBRO[hoja].iter_rows(values_only=True)
    return {f[0]: dict(zip(encabezado, f)) for f in filas if f[0] is not None}


OBSERVADAS, RAMAS, INDICADORES = _filas("Observadas"), _filas("D1a por rama"), _filas("Indicadores")
# Nombre en la planilla -> nombre en el motor, solo donde difieren. El promedio de la CGI se compara con el VAB anual de producción:
# son dos fuentes del INDEC y el control `entre_fuentes` exige que den lo mismo.
VARIABLE = {"VBP_2024": "VBP", "VAB_P_2024": "VAB_P", "VAB_2024_CGI": "VAB_P"}
RAMA = {"M_pub": "M_publica", "M_priv": "M_privada", "N_pub": "N_publica", "N_priv": "N_privada"}
COLUMNA = {"VAB_pb": "VAB_mo", "RTA": "RTA_mo", "IBM": "IMB_mo", "Horas_AR": "HA_reg", "Horas_ANR": "HA_noreg", "HA": "HA", "HNA": "HNA",
           "IMB_trabajo": "IMB_trabajo"}


def _coincide(planilla, del_motor: Decimal, tolerancia: Decimal) -> bool:
    return abs(Decimal(str(planilla)) - del_motor) <= tolerancia


def test_la_planilla_es_la_que_entrego_pablo():
    assert hashlib.sha256(PLANILLA.read_bytes()).hexdigest() == SHA256
    assert (len(OBSERVADAS), len(RAMAS), len(INDICADORES)) == (14, 18, 11)


@pytest.mark.parametrize("nombre", OBSERVADAS)
def test_observadas(nombre):
    assert _coincide(OBSERVADAS[nombre]["Valor 2024-T1"], CUENTA.valores[VARIABLE.get(nombre, nombre)][None].monto, TOL_MONTO)


@pytest.mark.parametrize("rama", RAMAS)
def test_por_rama(rama):
    for columna, variable in COLUMNA.items():
        esperado, v = RAMAS[rama][columna], CUENTA.valores[variable][RAMA.get(rama, rama)]
        if esperado is None:                       # la planilla deja vacías las celdas «///»: en el motor, cero estructural marcado
            assert v.monto == 0 and v.motivo == "no_corresponde", columna
        else:
            assert _coincide(esperado, v.monto, TOL_MONTO), columna


def test_indicadores():
    ind = CUENTA.indicadores
    valor = lambda n: INDICADORES[n]["Valor 2024-T1"]
    assert _coincide(valor("IMB_trabajo_total"), CUENTA.valores["IMB_trabajo"][None].monto, TOL_MONTO)
    for n in ("participacion_salarial", "benchmark_excedente", "participacion_laboral_ajustada"):
        assert _coincide(valor(n), Decimal(ind[n]["valor"]), TOL_COCIENTE), n
    # Ficha COB: el motor cuenta como cubiertas las ramas sin ingreso mixto; la planilla, no. Las dos partes tienen que cerrar.
    cob = ind["participacion_laboral_ajustada"]["cobertura"]
    assert _coincide(valor("cobertura_D1a"), Decimal(cob["ratio_vab"]) - Decimal(cob["de_la_cual_no_corresponde"]), TOL_COCIENTE)


def test_lo_que_se_publica_es_la_planilla_redondeada():
    p, valor = convencional.resumen(CUENTA), lambda n: INDICADORES[n]["Valor 2024-T1"]
    assert p["participacion_salarial_pct"] == round(100 * valor("participacion_salarial"), 1)
    assert p["participacion_ajustada_pct"] == round(100 * valor("participacion_laboral_ajustada"), 1)
    assert p["ingreso_mixto_trabajo_billones"] == round(valor("IMB_trabajo_total") / 1e6, 1)
    assert p["ingreso_mixto_billones"] == round(OBSERVADAS["IMB"]["Valor 2024-T1"] / 1e6, 1)
    assert p["cobertura_pct"] - p["sin_ingreso_mixto_pct"] == pytest.approx(round(100 * valor("cobertura_D1a"), 1))
    sin, mitad, todo = (x["pct"] for x in p["sensibilidad"])
    assert sin == p["participacion_salarial_pct"] < mitad < p["participacion_ajustada_pct"] < todo


def test_c_v_s_no_disponibles_en_los_dos():
    pares = {"c": "capital_constante_consumido", "v": "capital_variable", "s": "plusvalia", "s_sobre_v": "tasa_explotacion",
             "c_sobre_v": "composicion_capital", "p_prima": "tasa_ganancia"}
    for n, del_motor in pares.items():
        assert "no_disponible" in INDICADORES[n].values(), n
        assert CUENTA.indicadores[del_motor]["estado"] == "no_disponible" and CUENTA.indicadores[del_motor]["valor"] is None, n
