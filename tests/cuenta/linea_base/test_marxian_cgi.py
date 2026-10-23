"""Línea base de python/marxian_metrics.py (T01, T02, T03).

VERIFICAR antes de ejecutar: nombre/firma de `decompose_cgi_imo`, su alpha por defecto (0,5)
y las claves del resultado ("c", "v", "s", "total"). Si difieren, ajustar SOLO `_decompose`
y las claves; NO cambiar los valores esperados.
"""
from python import marxian_metrics as mm


def _decompose(cgi_ts):
    # <-- único punto de contacto con el código. Ajustar firma aquí si hace falta.
    return mm.decompose_cgi_imo(cgi_ts)


def _fila(vab, rta, imb, ebe):
    return {"RTA": rta, "IMB": imb, "EBE": ebe, "VAB_pb": vab}


def test_t01_c_es_el_residuo_distributivo():
    """H3: VAB = RTA + IMB + EBE + OINS con OINS = −3,17  =>  c = OINS."""
    d = _decompose({"2024-Q1": _fila(100.0, 40.0, 20.0, 43.17)})
    assert round(d["c"], 2) == -3.17
    assert round(d["total"], 2) == 100.0


def test_t02_faltantes_se_convierten_en_cero():
    """H1: sin EBE ni IMB, s = 0 y c = VAB − RTA (la fila 155,3 / 0 / 203,2 de Marxian Accounts)."""
    d = _decompose({"2024-Q1": {"RTA": 155.3, "VAB_pb": 358.5}})
    assert (round(d["v"], 1), round(d["s"], 1), round(d["c"], 1)) == (155.3, 0.0, 203.2)


def test_t03_suma_de_trimestres_sin_normalizar():
    """H2: dos trimestres iguales duplican el total (se suman valores anualizados)."""
    f = _fila(100.0, 40.0, 20.0, 43.17)
    uno = _decompose({"2024-Q1": f})
    dos = _decompose({"2024-Q1": f, "2024-Q2": f})
    assert round(dos["total"], 2) == round(2 * uno["total"], 2)
