"""Línea base de scripts/audit_2024q1.py (T08, T09, T10, T15).

Sin red: se parchea `_http_get`. El CSV es SINTÉTICO, reconstruido de la tabla del paso 2 de la
especificación (no son los valores reales del archivo del INDEC). Unidades: millones de pesos.
"""
import importlib.util
import json
import pathlib

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[3]
_spec = importlib.util.spec_from_file_location("audit_2024q1", ROOT / "scripts" / "audit_2024q1.py")
audit = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(audit)

HEADER = (
    "indice_tiempo,total_general_vab_pb,"
    "total_general_remuneracion_trabajo_asalariado,"
    "total_general_ingreso_bruto_mixto,total_general_imp_net_sub_actividad,"
    "total_general_excedente_explotacion_bruto\n"
)


def csv_row(vab, rta, imb, otros, ebe, fecha="2024-01-01"):
    return (HEADER + f"{fecha},{vab},{rta},{imb},{otros},{ebe}\n").encode()


def sin_red(monkeypatch, csv_bytes):
    """Devuelve el CSV; cualquier otra URL (API de series) falla -> el cross-check queda en WARN."""
    def fake_get(url, timeout=30):
        if url.endswith(".csv"):
            return csv_bytes
        raise audit.AuditError("sin red en tests")
    monkeypatch.setattr(audit, "_http_get", fake_get)


# Cierra exacto: 155,3 + 57,6 − 3,2 + 148,8 = 358,5 (billones, expresado en millones de pesos)
BASE = csv_row(358_500_000, 155_300_000, 57_600_000, -3_200_000, 148_800_000)


def test_t08_c_negativo_con_status_ok(monkeypatch):
    """H17: c es el residuo (= OTROS_IMP), queda negativo y el audit dice 'ok'."""
    sin_red(monkeypatch, BASE)
    r = audit.run_audit("2024-Q1", 0.5)
    m = r["metrics"]
    assert (m["v"], m["s"], m["c"]) == (184_100_000.0, 177_600_000.0, -3_200_000.0)
    assert m["c"] == m["otros_imp"]          # c no es capital constante: es OTROS_IMP
    assert r["status"] == "ok"               # línea base: todo en verde pese a c < 0


@pytest.mark.parametrize("alpha", [0.0, 0.25, 0.5, 1.0])
def test_t09_identity_value_siempre_ok(monkeypatch, alpha):
    """H16: c + v + s = VAB cierra por construcción para cualquier alpha (tautología)."""
    sin_red(monkeypatch, BASE)
    r = audit.run_audit("2024-Q1", alpha)
    ids = {c["id"]: c for c in r["checks"]}
    assert ids["identity_value"]["status"] == "ok"
    assert ids["ratio_sv"]["status"] == "ok"
    assert r["metrics"]["c"] == r["metrics"]["otros_imp"]


def test_t10_sin_nan_en_el_json(monkeypatch):
    """H18 (invertido en C2.4): con v = 0, s_v/c_v/p_prime (y ebe_rta, rta = 0) son None, no NaN,
    y el resultado se serializa con allow_nan=False."""
    sin_red(monkeypatch, csv_row(100, 0, 20, 0, 80))
    r = audit.run_audit("2024-Q1", 0.0)
    m = r["metrics"]
    assert (m["s_v"], m["c_v"], m["p_prime"], m["ebe_rta"]) == (None, None, None, None)
    json.dumps(r, allow_nan=False)


def test_t10b_serve_rechaza_nan_sin_salida_parcial(monkeypatch, capsys):
    """H23 (C2.4): serve.py serializa con allow_nan=False antes de escribir en stdout."""
    from python import serve
    monkeypatch.setattr(serve, "emit", lambda *a, **k: {"x": float("nan")})
    with pytest.raises(ValueError):
        serve.main(["--app", "a"])
    assert capsys.readouterr().out == ""


def test_t15_contrato_con_la_interfaz(monkeypatch):
    """BacktestingView.jsx depende de estas claves. No romperlas sin actualizar la UI."""
    sin_red(monkeypatch, BASE)
    r = audit.run_audit("2024-Q1", 0.5)
    for k in ("status", "quarter", "generated_at", "log", "checks", "metrics", "source"):
        assert k in r, k
    assert "csv_url" in r["source"]
    for k in ("v", "s", "c", "s_v", "identity_residual", "identity_pct"):
        assert k in r["metrics"], k
    assert all(isinstance(line, str) for line in r["log"])
    for ck in r["checks"]:
        assert {"id", "label", "status", "expected", "actual"} <= set(ck)
        assert ck["status"] in {"ok", "warn", "fail"}
