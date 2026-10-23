"""Línea base de python/data_loader.py (T04)."""
from python import data_loader


def test_t04_has_cgi_imo_cuenta_trimestres_no_variables():
    """H5: alcanza con que el trimestre exista, aunque falten EBE, IMB y OTROS_IMP."""
    ds = data_loader.DataSource(prefer_api=False)
    ds.cgi_imo_ts = lambda period: {"2024-Q1": {"RTA": 1.0, "VAB_pb": 2.0}}   # incompleto
    ds.timeseries = lambda period, mode: [{"q": "2024-Q1"}]
    assert ds.has_cgi_imo("milei") is True
