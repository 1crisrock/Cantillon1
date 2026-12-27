"""C6 · nivel 3 (definición económica): D1a, traza, indicadores y las cinco pruebas negativas.

Cada prueba negativa muestra primero que el contrato real pasa y después que el contrato roto se detecta.
"""
import copy
import subprocess
from dataclasses import replace
from decimal import Decimal
from pathlib import Path

import pytest

from python.cuenta import contrato, controles as ctl, convencional, d1a, indicadores, motor, negativas
from python.cuenta.operaciones import OperacionError
from python.cuenta.tipos import Estado, Valor, cero_estructural
from python.cuenta.traza import Traza

ROOT = Path(__file__).resolve().parents[3]
REAL = contrato.cargar()
CUENTA = motor.evaluar()
RAMAS = [*"ABCDEFGHIJKLMNOP"]


def V(m, rama, unidad="millones_ars", estado=Estado.OK, motivo=None):
    return Valor(None if m is None else Decimal(str(m)), unidad, "anualizado", estado, "x@1", rama, motivo)


# -- D1a ---------------------------------------------------------------------------------------------

def _d1a(filas, aperturas=None, ramas=None):
    """filas: {rama: (RTA, HA, HNA, IMB, VAB)}; IMB = '///' es «no corresponde»."""
    cols = [{}, {}, {}, {}, {}]
    for r, fila in filas.items():
        for i, x in enumerate(fila):
            u = "miles_horas" if i in (1, 2) else "millones_ars"
            cols[i][r] = cero_estructural(u, "anualizado", "x@1", r) if x == "///" else V(x, r, u, Estado.OK if x is not None else Estado.NO_DISPONIBLE)
    return d1a.imb_trabajo(*cols, ramas or list(filas), aperturas or {}, Traza())


def test_d1a_el_tope_se_aplica_por_rama_y_no_al_total():
    # A: 100/50 × 10 = 20 (< 90). B: 100/50 × 40 = 80, tope 30. Total 50; con el mínimo sobre el agregado daría 100.
    v, cob = _d1a({"A": (100, 50, 10, 90, 300), "B": (100, 50, 40, 30, 100)})
    assert (v["A"].monto, v["B"].monto, v[None].monto) == (20, 30, 50)
    assert cob.ratio == 1 and cob.estado == "parcial"            # ficha Q8: siempre parcial


@pytest.mark.parametrize("fila", [(100, 50, 10, -1, 100), (100, 0, 10, 30, 100), (100, 50, None, 30, 100)])
def test_d1a_rama_en_caso_limite_queda_afuera_nunca_en_cero(fila):
    v, cob = _d1a({"A": (100, 50, 10, 90, 300), "B": fila})
    assert v["B"].monto is None and v[None].monto == 20
    assert list(cob.pendientes) == ["B"] and cob.ratio == Decimal("0.75")


def test_d1a_sin_ninguna_rama_no_da_cero():
    v, cob = _d1a({"A": (100, 0, 10, 30, 100)})
    assert v[None].monto is None and cob.ratio is None


def test_d1a_no_corresponde_es_cero_estructural_marcado():
    v, cob = _d1a({"A": (100, 50, 10, 90, 300), "L": (100, 50, "///", "///", 100)})
    assert v["L"].monto == 0 and v["L"].motivo == "no_corresponde"
    assert (cob.ratio, cob.ratio_no_corresponde) == (1, Decimal("0.25"))


def test_d1a_ensenanza_se_calcula_por_apertura():
    # Con el total de M: 200/100 × 40 = 80, tope 60 → 60. Por apertura: privada 50/50 × 40 = 40; pública no corresponde.
    filas = {"M": (200, 100, 40, 60, 100), "M_publica": (150, 50, "///", "///", 60), "M_privada": (50, 50, 40, 60, 40)}
    v, cob = _d1a(filas, {"M": ["M_publica", "M_privada"]}, ["M"])
    assert v["M"].monto == 40 and v[None].monto == 40
    # Ficha COB: la parte pública cuenta como cubierta y su peso (60 de 100) se informa aparte.
    assert (cob.ratio, cob.ratio_no_corresponde) == (1, Decimal("0.6"))


def test_d1a_con_los_datos_reales():
    v = CUENTA.valores
    for r in RAMAS:
        x = v["IMB_trabajo"][r]
        assert x.ok and 0 <= x.monto <= v["IMB_mo"][r].monto, r
    assert v["IMB_trabajo"][None].monto == sum(v["IMB_trabajo"][r].monto for r in RAMAS)
    i = CUENTA.indicadores["participacion_laboral_ajustada"]
    assert i["estado"] == "parcial" and i["tipo"] == "escenario" and Decimal(i["cobertura"]["ratio_vab"]) == 1
    vab = v["VAB_mo"]
    sin_ingreso_mixto = sum(vab[r].monto for r in ("L", "P", "M_publica", "N_publica")) / vab[None].monto
    assert abs(Decimal(i["cobertura"]["de_la_cual_no_corresponde"]) - sin_ingreso_mixto) < Decimal("1e-12")


# -- indicadores -------------------------------------------------------------------------------------

def test_alpha_va_de_la_participacion_salarial_al_ingreso_mixto_completo():
    esc = {k: Decimal(x["valor"]) for k, x in CUENTA.indicadores["participacion_laboral_alpha"]["escenarios"].items()}
    v = CUENTA.valores
    assert esc["0"] == v["RTA_mo"][None].monto / v["VAB_mo"][None].monto
    assert esc["1"] == (v["RTA_mo"][None].monto + v["IMB_mo"][None].monto) / v["VAB_mo"][None].monto
    assert esc["0"] < Decimal(CUENTA.indicadores["participacion_laboral_ajustada"]["valor"]) < esc["1"]


@pytest.mark.parametrize("alpha", ["-0.1", "1.1"])
def test_alpha_fuera_de_rango_es_error(alpha):
    with pytest.raises(ValueError):
        indicadores.participacion_con_alpha(V(1, None), V(1, None), V(3, None), Decimal(alpha))


# -- traza -------------------------------------------------------------------------------------------

def test_la_traza_coincide_con_el_contrato():
    for n, d in {**REAL["variables"], **REAL["indicadores"]}.items():
        nodos = [x for x in CUENTA.traza.nodos if x["variable"] == n]
        if d.get("estado") == "no_disponible" or "referencia" in d:
            assert nodos == [], n                     # sin fórmula: no se ejecuta nada
            continue
        assert nodos, n
        esperada = "lectura" if d["tipo" if "tipo" in d else "estado"] == "observada" else d["operacion"]
        ejecutadas = {x["operacion"] for x in nodos}
        assert esperada in ejecutadas, n
        # La agregación de D1a y las sumas anidadas son las únicas operaciones extra.
        assert ejecutadas - {esperada} <= ({"suma", "suma_ramas"} if n in ("IMB_trabajo", "participacion_laboral_ajustada") else set()), n


def test_todo_valor_calculado_declara_insumos_con_version():
    for x in CUENTA.traza.nodos:
        if x["operacion"] != "lectura":
            assert x["insumos"] and all(i["version"] for i in x["insumos"]), x["variable"]


# -- pruebas negativas -------------------------------------------------------------------------------

def _roto(f):
    c = copy.deepcopy(REAL)
    f(c)
    return c


def _errores(c, prueba):
    return [e for e in ctl.errores_de_definicion(c) if e.startswith(prueba)]


def test_el_contrato_real_no_viola_ninguna_definicion():
    assert ctl.errores_de_definicion(REAL) == []


@pytest.mark.parametrize("insumos", [["VAB", "RTA"], [{"resta": ["VAB", "RTA"]}, "EBE"], ["VAB_mo", "IMB_trabajo"]])
def test_n1_c_no_sale_de_la_distribucion_del_vab(insumos):
    def romper(c):
        c["indicadores"]["capital_constante_consumido"] = {"operacion": "resta", "insumos": insumos, "estado": "calculable"}
    assert _errores(_roto(romper), "N1")
    with pytest.raises((motor.DefinicionError, contrato.ContratoInvalido)):
        motor.evaluar(_roto(romper))


def test_n1_tampoco_a_traves_de_una_variable_intermedia():
    def romper(c):
        c["variables"]["RESIDUO"] = {**c["variables"]["CI"], "insumos": ["VAB", "RTA"]}
        c["indicadores"]["capital_constante_consumido"] = {"referencia": "RESIDUO", "estado": "derivada"}
    assert _errores(_roto(romper), "N1")


@pytest.mark.parametrize("nombre", ctl.MARXISTAS)
def test_n2_un_no_disponible_no_devuelve_un_numero(nombre):
    assert CUENTA.indicadores[nombre]["valor"] is None and ctl.errores_de_resultado(CUENTA.indicadores) == []
    salida = copy.deepcopy(CUENTA.indicadores)
    salida[nombre]["valor"] = "0"                      # ni siquiera un cero
    assert ctl.errores_de_resultado(salida)
    c = _roto(lambda c: c["indicadores"].update({nombre: {"operacion": "cociente", "insumos": ["EBE", "RTA"], "estado": "calculable"}}))
    assert _errores(c, "N2")


def test_n3_no_mezcla_bases_unidades_versiones():
    mezclas = {"anual con anualizado": ["VBP", "VAB"], "unidades": ["RTA_mo", "HNA"], "versiones": ["RTA", "IMB_mo"]}
    for caso, insumos in mezclas.items():
        c = _roto(lambda c: c["indicadores"].update(mezcla={"operacion": "suma", "insumos": insumos, "estado": "calculable"}))
        with pytest.raises(OperacionError):
            motor.evaluar(c)
            pytest.fail(caso)


@pytest.mark.parametrize("extra", ["total_sector_publico", "M_privada", "A"])
def test_n3_ramas_superpuestas(extra):
    assert _errores(_roto(lambda c: c["ramas"]["conjunto"].append(extra)), "N3")


def test_n4_el_ccf_no_se_cuenta_dos_veces():
    def romper(c, s):
        c["variables"]["CCF"] = {**c["variables"]["VBP"]}
        c["indicadores"]["capital_constante_consumido"] = {"operacion": "suma", "insumos": ["CI", "CCF"], "estado": "calculable"}
        c["indicadores"]["plusvalia"] = {"operacion": "resta", "insumos": s, "estado": "calculable"}
    assert _errores(_roto(lambda c: romper(c, ["EBE", "OINS"])), "N4")
    assert not _errores(_roto(lambda c: romper(c, ["EBE", "CCF"])), "N4")     # excedente neto: no hay duplicación


def test_n5_alpha_solo_cambia_la_sensibilidad_de_d1a():
    otra = motor.evaluar(alphas=("0.2",))
    permitido = {"participacion_laboral_alpha"}
    assert CUENTA.indicadores["participacion_laboral_alpha"] != otra.indicadores["participacion_laboral_alpha"]
    assert ctl.errores_por_alpha(CUENTA.indicadores, otra.indicadores, permitido) == []
    assert CUENTA.valores == otra.valores
    rota = {**otra.indicadores, "participacion_salarial": {**otra.indicadores["participacion_salarial"], "valor": "0.9"}}
    assert ctl.errores_por_alpha(CUENTA.indicadores, rota, permitido) == ["N5 participacion_salarial: cambió con α"]


@pytest.mark.parametrize("funcion, prueba", [("errores_de_definicion", "N1_c_como_residuo"), ("errores_de_definicion", "N4_desgaste_dos_veces"),
                                              ("errores_de_resultado", "N2_no_disponible_con_numero"), ("errores_por_alpha", "N5_alfa_cambia_otra_cosa")])
def test_chequeos_avisa_si_una_prueba_negativa_deja_de_detectar(monkeypatch, funcion, prueba):
    assert set(negativas.correr().values()) == {True}
    monkeypatch.setattr(ctl, funcion, lambda *a, **k: [])
    assert negativas.correr()[prueba] is False


# -- el motor está validado y conectado por un solo módulo --------------------------------------------

def test_los_valores_del_motor_salen_por_un_solo_modulo():
    """Ficha VAL (IMD-7): validado solo para 2024-T1. La app recibe valores solo de convencional.py; negativas.py
    corre el motor para probar errores y devuelve sí o no (C8)."""
    assert (CUENTA.validacion["estado"], CUENTA.validacion["periodo"]) == ("validado", "2024-T1")
    usan = subprocess.run(["grep", "-rlE", r"^\s*(from|import) .*\bmotor\b", "--include=*.py", "python", "scripts"],
                          cwd=ROOT, capture_output=True, text=True).stdout.split()
    assert sorted(usan) == ["python/cuenta/convencional.py", "python/cuenta/negativas.py"]
    assert all(type(x) is bool for x in negativas.correr().values())


def test_no_se_publica_si_un_control_falla(monkeypatch):
    rota = replace(CUENTA, controles={**CUENTA.controles, "agregacion": replace(CUENTA.controles["agregacion"], ok=False)})
    monkeypatch.setattr(motor, "evaluar", lambda: rota)
    with pytest.raises(ValueError, match="agregacion"):
        convencional.publicar()
