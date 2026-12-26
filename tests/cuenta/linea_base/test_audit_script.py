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
    """Sustituye el CSV congelado; el cross-check falla -> queda en WARN.

    Desde «no disponible» el audit lee data/congelado (no descarga, H15); además se bloquea la red.
    """
    def sin_cross():
        raise audit.AuditError("sin cross-check en tests")
    def sin_http(url, timeout=30):
        raise AssertionError(f"el audit no debe descargar: {url}")
    monkeypatch.setattr(audit, "_leer_csv", lambda: csv_bytes)
    monkeypatch.setattr(audit, "_leer_crosscheck", sin_cross)
    monkeypatch.setattr(audit, "_http_get", sin_http)


# Cierra exacto: 155,3 + 57,6 − 3,2 + 148,8 = 358,5 (billones, expresado en millones de pesos)
BASE = csv_row(358_500_000, 155_300_000, 57_600_000, -3_200_000, 148_800_000)


def test_t08_c_no_disponible_no_residuo(monkeypatch):
    """H17 (invertido, feedback de Pablo punto 3): c ya no es el residuo OTROS_IMP; c, v, s y los
    cocientes salen None (no disponible). La cuenta convencional se publica tal cual."""
    sin_red(monkeypatch, BASE)
    r = audit.run_audit("2024-Q1", 0.5)
    m = r["metrics"]
    assert (m["v"], m["s"], m["c"]) == (None, None, None)
    assert (m["s_v"], m["c_v"], m["p_prime"]) == (None, None, None)
    assert m["otros_imp"] == -3_200_000.0
    assert m["participacion_salarial"] == round(155_300_000 / 358_500_000, 6)
    assert m["participacion_ajustada_alpha"] == round((155_300_000 + 0.5 * 57_600_000) / 358_500_000, 6)
    assert r["status"] == "ok"               # los controles que quedan son de la cuenta convencional


@pytest.mark.parametrize("alpha", [0.0, 0.25, 0.5, 1.0])
def test_t09_sin_identidad_tautologica(monkeypatch, alpha):
    """H16 (invertido): se quitan identity_value y ratio_sv (cerraban por construcción). El residuo
    publicado es el de la identidad de la CGI, y α solo mueve la participación ajustada."""
    sin_red(monkeypatch, BASE)
    r = audit.run_audit("2024-Q1", alpha)
    ids = {c["id"] for c in r["checks"]}
    assert "identity_value" not in ids and "ratio_sv" not in ids
    assert "identity_closure" in ids
    assert r["metrics"]["identity_residual"] == 0.0
    assert r["metrics"]["c"] is None


def test_t09b_no_descarga(monkeypatch):
    """H15 (invertido): sin parche, el audit lee data/congelado con SHA verificado y no usa la red."""
    def sin_http(url, timeout=30):
        raise AssertionError(f"el audit no debe descargar: {url}")
    monkeypatch.setattr(audit, "_http_get", sin_http)
    r = audit.run_audit("2024-Q1", 0.5)
    assert r["status"] == "ok"
    assert r["metrics"]["c"] is None
    assert {c["status"] for c in r["checks"]} == {"ok"}


def test_t10_sin_nan_en_el_json(monkeypatch):
    """H18 (invertido en C2.4): con v = 0, s_v/c_v/p_prime (y ebe_rta, rta = 0) son None, no NaN,
    y el resultado se serializa con allow_nan=False."""
    sin_red(monkeypatch, csv_row(100, 0, 20, 0, 80))
    r = audit.run_audit("2024-Q1", 0.0)
    m = r["metrics"]
    assert (m["s_v"], m["c_v"], m["p_prime"], m["ebe_rta"]) == (None, None, None, None)
    assert m["participacion_salarial"] == 0.0
    json.dumps(r, allow_nan=False)


def test_t10b_serve_rechaza_nan_sin_salida_parcial(monkeypatch, capsys):
    """H23 (C2.4) + H22 (C7, invertido): con NaN no sale ningún dato parcial; desde C7 sale un único
    JSON de error estructurado (código 1) en lugar de una excepción con stdout vacío."""
    import json
    from python import serve
    monkeypatch.setattr(serve, "emit", lambda *a, **k: {"x": float("nan")})
    assert serve.main(["--app", "a"]) == 1
    out = capsys.readouterr().out
    assert "NaN" not in out
    err = json.loads(out)["error"]
    assert (err["tipo"], err["clase"]) == ("error_motor", "ValueError")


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


def test_t15b_estado_de_cada_metrica_viene_en_el_payload(monkeypatch):
    """C9: BacktestingView pinta cada fila con `estados`, no lo infiere. Un no_disponible nunca trae número."""
    sin_red(monkeypatch, BASE)
    r = audit.run_audit("2024-Q1", 0.5)
    e = r["estados"]
    assert set(e) <= set(r["metrics"])
    assert set(e.values()) <= {"publicado", "calculado", "escenario", "no_disponible"}
    for k, estado in e.items():
        if estado == "no_disponible":
            assert r["metrics"][k] is None, k
        else:
            assert r["metrics"][k] is not None, k
    assert e["participacion_ajustada_alpha"] == "escenario"
    assert {e[k] for k in ("c", "v", "s", "s_v", "c_v", "p_prime")} == {"no_disponible"}


def test_registro_en_dos_idiomas():
    """El idioma cambia los textos, no los números ni los estados; y el paso 3 dice FAIL si un control no coincide."""
    import scripts.audit_2024q1 as aud
    assert aud.TEXTOS["es"].keys() == aud.TEXTOS["en"].keys()
    es, en = aud.run_audit("2024-Q1", 0.5), aud.run_audit("2024-Q1", 0.5, "en")
    assert es["metrics"] == en["metrics"] and es["estados"] == en["estados"] and es["status"] == en["status"] == "ok"
    assert [c["status"] for c in es["checks"]] == [c["status"] for c in en["checks"]]
    assert all(a != b for a, b in zip(es["log"], en["log"]))
    assert not any("{" in linea for linea in es["log"] + en["log"])


def test_registro_no_dice_ok_si_no_coincide(monkeypatch):
    import scripts.audit_2024q1 as aud
    real = aud.fetch_crosscheck
    monkeypatch.setattr(aud, "fetch_crosscheck", lambda q: {**real(q), "rta_api": 1.0})
    r = aud.run_audit("2024-Q1", 0.5)
    assert r["status"] == "fail" and r["log"][2].endswith("FAIL") and "NO coinciden" in r["log"][2]
