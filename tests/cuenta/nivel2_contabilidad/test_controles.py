"""C6 · nivel 2 (contabilidad): controles 1 a 5 sobre los datos congelados y sobre datos rotos a propósito.

Ningún test escribe acá un resultado del motor: la comparación con valores esperados es de la planilla de Pablo (IMD-7).
"""
from decimal import Decimal

import pytest

from python.cuenta import controles as ctl
from python.cuenta import motor
from python.cuenta.lector import Lector
from python.cuenta.tipos import Estado, Valor

CUENTA = motor.evaluar()


def V(m, rama="A", unidad="millones_ars", temporalidad="anualizado", version="x@1", estado=Estado.OK):
    return Valor(None if m is None else Decimal(str(m)), unidad, temporalidad, estado, version, rama)


def test_los_seis_controles_cierran_con_las_fuentes_congeladas():
    assert set(CUENTA.controles) == {"carga_cgi", "misma_edicion_cgi", "agregacion", "entre_fuentes", "precios_mercado", "cobertura"}
    assert {k: r.errores for k, r in CUENTA.controles.items() if not r.ok} == {}
    assert len(CUENTA.controles["carga_cgi"].filas) == 18        # 17 ramas y el total
    assert len(CUENTA.controles["entre_fuentes"].filas) == 17    # 16 ramas y el total: la producción no trae «Sin distribuir»


@pytest.mark.parametrize("periodo", ["2016-T1", "2020-T2", "2026-T2"])
def test_la_capa_convencional_corre_en_otros_trimestres(periodo):
    c = motor.evaluar(periodo=periodo)
    assert all(r.ok for r in c.controles.values())
    assert c.indicadores["participacion_salarial"]["estado"] == "ok"
    for n in ("participacion_laboral_ajustada", "consumo_intermedio"):       # ficha Q9
        assert c.indicadores[n]["valor"] is None and c.indicadores[n]["estado"] == "no_disponible"
    assert "participacion_laboral_alpha" not in c.indicadores


@pytest.mark.parametrize("dif,ok", [("1", True), ("-1", True), ("1.01", False)])
def test_tolerancia_absoluta(dif, ok):
    r = ctl.comparar("t", [([V(100 + Decimal(dif))], [V(100)])], {"tipo": "absoluta_millones_ars", "valor": 1})
    assert r.ok is ok


def test_tolerancia_relativa_y_cero():
    rel = {"tipo": "relativa_pct", "valor": 0.01}
    assert ctl.comparar("t", [([V(10000)], [V(9999)])], rel).ok
    assert not ctl.comparar("t", [([V(10000)], [V(9998)])], rel).ok
    cero = {"tipo": "absoluta_millones_ars", "valor": 0}
    assert ctl.comparar("t", [([V("0.1")], [V("0.1")])], cero).ok
    assert not ctl.comparar("t", [([V("0.1")], [V("0.1000001")])], cero).ok


@pytest.mark.parametrize("otro", [V(1, unidad="miles_horas"), V(1, temporalidad="anual"), V(1, rama="B"),
                                  V(None, estado=Estado.NO_DISPONIBLE)])
def test_un_control_no_compara_bases_distintas_ni_datos_faltantes(otro):
    assert not ctl.comparar("t", [([V(1)], [otro])], {"tipo": "absoluta_millones_ars", "valor": 1}).ok


def test_un_control_sin_comparaciones_no_pasa():
    assert not ctl.comparar("t", [], {"tipo": "absoluta_millones_ars", "valor": 1}).ok


def _con_dato_alterado(monkeypatch, variable, rama, factor):
    leer = Lector.leer

    def falso(self, nombre, v):
        out = dict(leer(self, nombre, v))
        if nombre == variable:
            x = out[rama]
            out[rama] = Valor(x.monto * Decimal(factor), x.unidad, x.temporalidad, x.estado, x.version_fuente, x.rama)
        return out
    monkeypatch.setattr(Lector, "leer", falso)
    return motor.evaluar()


def test_si_entre_fuentes_falla_el_consumo_intermedio_queda_bloqueado(monkeypatch):
    c = _con_dato_alterado(monkeypatch, "VAB_P", "D", "1.001")
    assert not c.controles["entre_fuentes"].ok
    assert {v.estado for v in c.valores["CI"].values()} == {Estado.BLOQUEADO}
    assert c.indicadores["consumo_intermedio"]["valor"] is None and c.indicadores["consumo_intermedio"]["estado"] == "bloqueado"
    assert c.indicadores["participacion_salarial"]["estado"] == "ok"          # no depende de la producción


@pytest.mark.parametrize("variable,rama,control", [("RTA", "D", "carga_cgi"), ("RTA_mo", "D", "misma_edicion_cgi"),
                                                   ("HA_reg", "M_privada", "agregacion"), ("PIB_PM_2024", None, "precios_mercado")])
def test_cada_control_detecta_su_error(monkeypatch, variable, rama, control):
    assert not _con_dato_alterado(monkeypatch, variable, rama, "1.01").controles[control].ok


def test_consumo_intermedio_es_vbp_menos_vab_en_todas_las_ramas():
    v = CUENTA.valores
    for r in [*"ABCDEFGHIJKLMNOP", None]:
        assert v["CI"][r].monto == v["VBP"][r].monto - v["VAB_P"][r].monto and v["CI"][r].temporalidad == "anual"


def test_una_etiqueta_repetida_o_ausente_detiene_la_lectura():
    from python.cuenta.fuentes import FuenteError
    from python.cuenta.lector import _fila_unica

    class Hoja:
        name, nrows = "hoja", 3
        cell_value = staticmethod(lambda r, c: ["Pesca", "Pesca", "Agro"][r])
    assert _fila_unica(Hoja, 0, "Agro") == 2
    for etiqueta in ("Pesca", "Minas"):
        with pytest.raises(FuenteError):
            _fila_unica(Hoja, 0, etiqueta)
