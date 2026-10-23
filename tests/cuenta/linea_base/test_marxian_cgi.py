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


# --- C1c: decompose_cgi_imo_quarterly (mismo patrón .get(x, 0.0) que T02, por trimestre) ---

def _decompose_q(cgi_ts, alpha=0.5):
    return mm.decompose_cgi_imo_quarterly(cgi_ts, imb_alpha=alpha)


def test_t02b_trimestral_faltantes_se_convierten_en_cero():
    """H1: trimestre con solo RTA y VAB_pb -> s = 0 y c = VAB − RTA."""
    (r,) = _decompose_q({"2024-Q1": {"RTA": 155.3, "VAB_pb": 358.5}})
    assert r == {
        "q": "2024-Q1", "c": 203.2, "v": 155.3, "s": 0.0, "total": 358.5,
        "c_v": 1.308, "s_v": 0.0, "p_prime": 0.0,
    }


def test_t02c_trimestral_completo_alpha_05():
    """Trimestre completo con α = 0,5: v = RTA + α·IMB, s = EBE + (1−α)·IMB, c = residuo."""
    (r,) = _decompose_q({"2024-Q1": _fila(100.0, 40.0, 20.0, 43.17)}, alpha=0.5)
    assert r == {
        "q": "2024-Q1", "c": -3.17, "v": 50.0, "s": 53.17, "total": 100.0,
        "c_v": -0.063, "s_v": 1.063, "p_prime": 1.135,
    }


def test_t02d_trimestral_vacio_todo_cero():
    """H1: trimestre sin ninguna variable -> todo 0 (ni RTA ni VAB_pb levantan error)."""
    (r,) = _decompose_q({"2024-Q1": {}})
    assert r == {
        "q": "2024-Q1", "c": 0.0, "v": 0.0, "s": 0.0, "total": 0.0,
        "c_v": None, "s_v": None, "p_prime": None,
    }
