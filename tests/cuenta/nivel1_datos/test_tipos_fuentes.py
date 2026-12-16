"""C5 · nivel 1 (datos): Valor, Periodo (Q10) y lector de fuentes con verificación de hash."""
import copy
import shutil
from decimal import Decimal

import pytest

from python.cuenta import contrato, fuentes
from python.cuenta.tipos import Estado, Periodo, Valor, ValorInvalido, a_decimal


def _v(monto, estado=Estado.OK, **kw):
    base = dict(unidad="millones_ars", temporalidad="anualizado", version_fuente="cgi_imo@x", rama="A")
    base.update(kw)
    return Valor(monto=monto, estado=estado, **base)


def test_valor_ok_exige_decimal_finito():
    assert _v(Decimal("1.5")).ok
    with pytest.raises(ValorInvalido):
        _v(1.5)                      # float: no
    with pytest.raises(ValorInvalido):
        _v(None)                     # ok sin monto: no
    with pytest.raises(ValorInvalido):
        _v(Decimal("NaN"))


@pytest.mark.parametrize("estado", [Estado.NO_DISPONIBLE, Estado.PENDIENTE, Estado.BLOQUEADO])
def test_valor_no_ok_nunca_lleva_monto(estado):
    assert _v(None, estado).monto is None
    with pytest.raises(ValorInvalido):
        _v(Decimal(0), estado)       # regla 2: nunca 0


def test_temporalidad_desconocida():
    with pytest.raises(ValorInvalido):
        _v(Decimal(1), temporalidad="mensual")


@pytest.mark.parametrize("texto", ["", "  ", "nan", "NaN", "inf", "-Infinity", None])
def test_a_decimal_rechaza_vacios_y_no_finitos(texto):
    with pytest.raises(ValorInvalido):
        a_decimal(texto)


def test_a_decimal_exacto():
    assert a_decimal("358465219.40847397") == Decimal("358465219.40847397")


def test_periodo_formato_q10():
    p = Periodo.parse("2024-T1")
    assert str(p) == "2024-T1" and p == Periodo(2024, 1)
    assert Periodo.desde_indice_tiempo("2024-10-01") == Periodo(2024, 4)
    for malo in ("2024-Q1", "2024T1", "2024-T5", "24-T1"):
        with pytest.raises(ValorInvalido):
            Periodo.parse(malo)
    with pytest.raises(ValorInvalido):
        Periodo.desde_indice_tiempo("2024-02-01")


def test_fuentes_reales_verifican():
    v = fuentes.verificar_todas(contrato.cargar())
    assert v["cgi_imo"].version.startswith("cgi_imo@ed0af42f")
    assert v["produccion"].version.startswith("produccion@6c9677e2")


def test_fuente_alterada_falla(tmp_path):
    c = contrato.cargar()
    destino = tmp_path / "data" / "congelado"
    destino.mkdir(parents=True)
    original = fuentes.RAIZ / c["fuentes"]["cgi_imo"]["archivo"]
    copia = destino / original.name
    shutil.copy(original, copia)
    with open(copia, "a", encoding="utf-8") as f:
        f.write("# alterado\n")
    with pytest.raises(fuentes.FuenteError, match="SHA-256"):
        fuentes.verificar(c, "cgi_imo", raiz=tmp_path)


def test_fuente_sin_hash_falla():
    c = copy.deepcopy(contrato.cargar())
    c["fuentes"]["cgi_imo"]["sha256"] = "PENDIENTE"
    with pytest.raises(fuentes.FuenteError):
        fuentes.verificar(c, "cgi_imo")


# Ficha NC: celdas «no corresponde» (///)
from python.cuenta.tipos import NO_CORRESPONDE, desde_celda  # noqa: E402

_C = dict(unidad="millones_ars", temporalidad="anualizado", version_fuente="cgi_insumo_mano_obra@x", rama="L")


def test_no_corresponde_es_cero_estructural_marcado():
    v = desde_celda("///", "///", **_C)
    assert v.ok and v.monto == 0 and v.motivo == NO_CORRESPONDE


def test_celda_vacia_sigue_no_disponible():
    v = desde_celda("", "///", **_C)
    assert v.estado is Estado.NO_DISPONIBLE and v.monto is None


@pytest.mark.parametrize("celda", ["abc", "nan", "inf", "-"])
def test_celda_corrupta_falla(celda):
    with pytest.raises(ValorInvalido):
        desde_celda(celda, "///", **_C)


def test_celda_numerica():
    assert desde_celda(1234.5, "///", **_C).monto == Decimal("1234.5")
