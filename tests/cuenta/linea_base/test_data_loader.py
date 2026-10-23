"""Línea base de python/data_loader.py (T04).

T04 invertido en C2.1 (H5): has_cgi_imo exige RTA, EBE, IMB, VAB_pb y OTROS_IMP en cada trimestre.
"""
from python import data_loader


def _ds(cgi_ts):
    ds = data_loader.DataSource(prefer_api=False)
    ds.cgi_imo_ts = lambda period: cgi_ts
    ds.timeseries = lambda period, mode: [{"q": "2024-Q1"}]
    return ds


def test_t04_has_cgi_imo_exige_las_cinco_variables():
    """H5: un trimestre con solo RTA y VAB_pb ya no cuenta como dato disponible."""
    ds = _ds({"2024-Q1": {"RTA": 1.0, "VAB_pb": 2.0}})   # incompleto
    assert ds.has_cgi_imo("milei") is False


def test_t04b_has_cgi_imo_con_trimestre_completo():
    """Control: con las cinco variables presentes sigue devolviendo True."""
    fila = {"RTA": 1.0, "EBE": 1.0, "IMB": 1.0, "VAB_pb": 2.0, "OTROS_IMP": -1.0}
    assert _ds({"2024-Q1": fila}).has_cgi_imo("milei") is True
