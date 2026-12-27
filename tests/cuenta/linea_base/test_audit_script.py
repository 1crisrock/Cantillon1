"""scripts/audit_2024q1.py, que alimenta Chequeos (T08, T09, T10, T15). Desde C8 corre el motor: los tests usan los archivos congelados.

Para provocar fallas se altera la cuenta que devuelve el motor, no los archivos.
"""
import json
import urllib.request
from dataclasses import replace

import pytest

from python.cuenta import convencional
from scripts import audit_2024q1 as audit

CUENTA = convencional.trimestre("2024-T1")
ALFAS = ("participacion_alfa_0", "participacion_alfa_05", "participacion_alfa_1")


def con(monkeypatch, cuenta):
    monkeypatch.setattr(audit.convencional, "trimestre", lambda periodo: cuenta)


def test_t08_los_valores_son_los_del_motor():
    """H17 (C8): el script ya no calcula. c, v, s y sus cocientes siguen en None, con sus requisitos."""
    r = audit.run_audit("2024-Q1")
    m, ind = r["metrics"], CUENTA.indicadores
    assert r["engine"] == "cuenta" and r["status"] == "ok"
    assert m["otros_imp"] == round(float(CUENTA.valores["OINS"][None].monto), 2)
    assert m["participacion_salarial"] == round(float(ind["participacion_salarial"]["valor"]), 6)
    assert m["participacion_ajustada"] == round(float(ind["participacion_laboral_ajustada"]["valor"]), 6)
    esc = ind["participacion_laboral_alpha"]["escenarios"]
    assert [m[k] for k in ALFAS] == [round(float(esc[a]["valor"]), 6) for a in ("0", "0.5", "1")]
    assert [m[k] for k in audit.MARXISTAS] == [None] * 6
    assert "D2" in r["requisitos"]["capital_variable"]


def test_t08b_coincide_con_lo_que_publica_cuentas_marxistas():
    """Nivel 4: el mismo indicador da lo mismo en las dos pantallas."""
    m, p = audit.run_audit("2024-Q1")["metrics"], convencional.publicar()[1]
    assert round(100 * m["participacion_ajustada"], 1) == p["participacion_ajustada_pct"]
    assert round(100 * m["participacion_salarial"], 1) == p["participacion_salarial_pct"]
    assert [round(100 * m[k], 1) for k in ALFAS] == [x["pct"] for x in p["sensibilidad"]]


def test_t09_controles_del_motor_y_sin_identidad_tautologica():
    """H16: no hay identity_value ni ratio_sv. El residuo publicado sale del control carga_cgi."""
    r = audit.run_audit("2024-Q1")
    ids = {c["id"] for c in r["checks"]}
    assert not ids & {"identity_value", "ratio_sv"}
    assert {"fuentes", "negativas", *CUENTA.controles} <= ids and {"entre_fuentes", "precios_mercado"} <= ids
    assert {c["status"] for c in r["checks"]} == {"ok"}
    total = next(f for f in CUENTA.controles["carga_cgi"].filas if f["rama"] == "total")
    assert r["metrics"]["identity_residual"] == round(float(total["diferencia"]), 6)


def test_t09b_no_descarga(monkeypatch):
    """H15: lee data/congelado con SHA verificado y no usa la red."""
    def sin_red(*a, **k):
        raise AssertionError("Chequeos no debe descargar")
    monkeypatch.setattr(urllib.request, "urlopen", sin_red)
    assert audit.run_audit("2024-Q1")["status"] == "ok"


def test_fuera_de_2024t1_solo_la_capa_convencional():
    """Ficha Q9: sin ajustada ni α en otros trimestres. El INDEC rotula los datos como definitivos, provisorios o preliminares."""
    for q, condicion in (("2016-Q1", "definitivo"), ("2023-Q4", "definitivo"), ("2024-Q2", "provisorio"), ("2026-Q2", "preliminar")):
        r = audit.run_audit(q)
        assert (r["status"], r["condicion"]) == ("ok", condicion), q
        for k in ("participacion_ajustada", *ALFAS):
            assert (r["metrics"][k], r["estados"][k]) == (None, "no_disponible"), (q, k)
        assert r["metrics"]["participacion_salarial"] > 0
        assert not {"entre_fuentes", "precios_mercado"} & {c["id"] for c in r["checks"]}


def test_si_un_control_falla_se_ve_y_bloquea_la_ajustada(monkeypatch):
    malo = replace(CUENTA.controles["agregacion"], ok=False, errores=["total: diferencia 5"])
    con(monkeypatch, replace(CUENTA, controles={**CUENTA.controles, "agregacion": malo}))
    r = audit.run_audit("2024-Q1")
    c = next(c for c in r["checks"] if c["id"] == "agregacion")
    assert (r["status"], c["status"]) == ("fail", "fail") and "diferencia 5" in c["detail"]
    assert r["log"][3].endswith("FAIL")
    for k in ("participacion_ajustada", *ALFAS):
        assert (r["metrics"][k], r["estados"][k]) == (None, "bloqueado"), k


def test_si_el_motor_deja_de_detectar_un_error_se_ve(monkeypatch):
    monkeypatch.setattr(audit.negativas, "correr", lambda: {"N1": True, "N2": False})
    r = audit.run_audit("2024-Q1")
    assert r["status"] == "fail" and r["log"][5].endswith("FAIL")


def test_t10_sin_nan_en_el_json(monkeypatch):
    """H18: un cociente sin valor sale None, no NaN, y el resultado se serializa con allow_nan=False."""
    ind = {**CUENTA.indicadores, "benchmark_excedente": {**CUENTA.indicadores["benchmark_excedente"], "valor": None}}
    con(monkeypatch, replace(CUENTA, indicadores=ind))
    r = audit.run_audit("2024-Q1")
    assert r["metrics"]["ebe_rta"] is None and r["estados"]["ebe_rta"] != "calculado"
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


def test_t15_contrato_con_la_interfaz():
    """BacktestingView.jsx depende de estas claves. No romperlas sin actualizar la UI."""
    r = audit.run_audit("2024-Q1")
    for k in ("status", "quarter", "condicion", "generated_at", "log", "checks", "metrics", "estados", "requisitos", "trace", "source"):
        assert k in r, k
    assert "csv_url" in r["source"]
    for k in ("v", "s", "c", "s_v", "identity_residual", "identity_pct", "cobertura_pct"):
        assert k in r["metrics"], k
    assert all(isinstance(line, str) for line in r["log"])
    for ck in r["checks"]:
        assert {"id", "label", "status", "expected", "actual"} <= set(ck)
        assert ck["status"] in {"ok", "warn", "fail"}
    assert {"variable", "rama", "operacion", "insumos", "resultado", "estado"} <= set(r["trace"][0])


def test_t15b_estado_de_cada_metrica_viene_en_el_payload():
    """C9: BacktestingView pinta cada fila con `estados`, no lo infiere. Un no_disponible nunca trae número."""
    r = audit.run_audit("2024-Q1")
    e = r["estados"]
    assert set(e) <= set(r["metrics"])
    for k, estado in e.items():
        assert (r["metrics"][k] is None) == (estado == "no_disponible"), k
    assert e["participacion_ajustada"] == "parcial" and {e[k] for k in ALFAS} == {"escenario"}      # fichas Q8 y D1a
    assert {e[k] for k in audit.MARXISTAS} == {"no_disponible"}


def test_registro_en_dos_idiomas():
    """El idioma cambia los textos, no los números ni los estados."""
    assert audit.TEXTOS["es"].keys() == audit.TEXTOS["en"].keys()
    for q in ("2024-Q1", "2019-Q3"):
        es, en = audit.run_audit(q), audit.run_audit(q, "en")
        assert es["metrics"] == en["metrics"] and es["estados"] == en["estados"] and es["status"] == en["status"] == "ok"
        assert [c["status"] for c in es["checks"]] == [c["status"] for c in en["checks"]]
        assert all(a != b for a, b in zip(es["log"], en["log"]))
        assert not any("{" in x for d in (es, en) for x in d["log"] + [c[k] for c in d["checks"] for k in ("label", "expected", "actual")])


def test_registro_no_dice_ok_si_no_coincide(monkeypatch):
    real = audit.fetch_crosscheck
    monkeypatch.setattr(audit, "fetch_crosscheck", lambda q: {**real(q), "rta_api": 1.0})
    r = audit.run_audit("2024-Q1")
    assert r["status"] == "fail" and r["log"][2].endswith("FAIL") and "NO coinciden" in r["log"][2]


def test_sin_series_de_la_api_queda_sin_verificar(monkeypatch):
    def sin_datos(q):
        raise audit.AuditError("sin datos")
    monkeypatch.setattr(audit, "fetch_crosscheck", sin_datos)
    r = audit.run_audit("2024-Q1")
    assert [c["status"] for c in r["checks"] if c["id"].startswith("api_")] == ["warn"] * 4
