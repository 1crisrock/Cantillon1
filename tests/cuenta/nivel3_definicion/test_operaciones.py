"""C5 · nivel 3 (definición): operaciones de lista cerrada."""
from decimal import Decimal

import pytest

from python.cuenta import operaciones as op
from python.cuenta.tipos import Estado, Valor


def V(m, estado=Estado.OK, unidad="millones_ars", temporalidad="anualizado", version="cgi_imo@x", rama="A", motivo=None):
    return Valor(monto=None if m is None else Decimal(str(m)), unidad=unidad, temporalidad=temporalidad,
                 estado=estado, version_fuente=version, rama=rama, motivo=motivo)


def test_lista_cerrada():
    assert op.LISTA_CERRADA == ("suma", "resta", "producto", "cociente", "minimo", "salario_equivalente_hora")


def test_aritmetica_basica():
    assert op.suma(V(1), V(2), V(3)).monto == 6
    assert op.resta(V(10), V(4)).monto == 6
    assert op.minimo(V(10), V(4)).monto == 4
    q = op.cociente(V(1), V(4))
    assert q.monto == Decimal("0.25") and q.unidad == "ratio"
    assert op.producto(V(10), V("0.5", unidad="ratio")).monto == 5


@pytest.mark.parametrize("campo,valor", [
    ("unidad", "millones_horas"), ("temporalidad", "anual"), ("version", "produccion@y"), ("rama", "B"),
])
def test_insumos_incompatibles_son_error(campo, valor):
    otro = V(2, **{campo: valor})
    for f in (lambda: op.suma(V(1), otro), lambda: op.resta(V(1), otro),
              lambda: op.minimo(V(1), otro), lambda: op.cociente(V(1), otro)):
        with pytest.raises(op.OperacionError):
            f()


def test_anual_con_anualizado_es_error():
    # Regla 5 y ficha VBP: VBP anual nunca con VAB trimestral anualizado
    with pytest.raises(op.OperacionError):
        op.resta(V(969, temporalidad="anual"), V(490))


def test_producto_exige_ratio():
    with pytest.raises(op.OperacionError):
        op.producto(V(10), V(2))


@pytest.mark.parametrize("estado", [Estado.NO_DISPONIBLE, Estado.PENDIENTE, Estado.BLOQUEADO])
def test_estado_no_ok_se_propaga_sin_monto(estado):
    r = op.suma(V(1), V(None, estado))
    assert r.estado is estado and r.monto is None


def test_propaga_el_estado_mas_grave():
    r = op.suma(V(None, Estado.PENDIENTE), V(None, Estado.BLOQUEADO), V(None, Estado.NO_DISPONIBLE))
    assert r.estado is Estado.BLOQUEADO


def test_cociente_por_cero_no_disponible():
    r = op.cociente(V(1), V(0))
    assert r.estado is Estado.NO_DISPONIBLE and r.monto is None


def _sal(rta, ha, hna, imb, rama="A"):
    return op.salario_equivalente_hora(
        V(rta, rama=rama), V(ha, unidad="millones_horas", rama=rama),
        V(hna, unidad="millones_horas", rama=rama), V(imb, rama=rama))


def test_salario_equivalente_hora():
    # (100 / 50) × 10 = 20 < IMB 30  -> 20
    assert _sal(100, 50, 10, 30).monto == 20
    # tope en el IMB de la rama: (100 / 50) × 20 = 40 > 30 -> 30
    assert _sal(100, 50, 20, 30).monto == 30


@pytest.mark.parametrize("rta,ha,hna,imb", [(100, 50, 10, -1), (100, 0, 10, 30), (100, 50, -1, 30)])
def test_salario_equivalente_casos_limite_pendiente(rta, ha, hna, imb):
    r = _sal(rta, ha, hna, imb)
    assert r.estado is Estado.PENDIENTE and r.monto is None


def test_salario_equivalente_solo_por_rama():
    with pytest.raises(op.OperacionError):
        _sal(100, 50, 10, 30, rama=None)


def test_salario_equivalente_horas_no_disponibles():
    # Q4: si HA/HNA no están, IMB_trabajo queda no_disponible (nunca 0)
    r = op.salario_equivalente_hora(V(100), V(None, Estado.NO_DISPONIBLE, unidad="millones_horas"),
                                    V(None, Estado.NO_DISPONIBLE, unidad="millones_horas"), V(30))
    assert r.estado is Estado.NO_DISPONIBLE and r.monto is None
