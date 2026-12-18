"""Línea base de python/marxian_metrics.py (T01, T02, T03).

VERIFICAR antes de ejecutar: nombre/firma de `decompose_cgi_imo`, su alpha por defecto (0,5)
y las claves del resultado ("c", "v", "s", "total"). Si difieren, ajustar SOLO `_decompose`
y las claves; NO cambiar los valores esperados.
"""
import json

import pytest

from python import data_loader, payloads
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


def test_t02_faltante_lanza_error():
    """H1 (invertido en C2.2): sin EBE ni IMB ya no da s = 0 / c = VAB − RTA; lanza MissingDataError."""
    with pytest.raises(mm.MissingDataError) as exc:
        _decompose({"2024-Q1": {"RTA": 155.3, "VAB_pb": 358.5}})
    assert (exc.value.variable, exc.value.quarter) == ("EBE", "2024-Q1")


def test_t03_suma_de_trimestres_sin_normalizar():
    """H2: dos trimestres iguales duplican el total (se suman valores anualizados)."""
    f = _fila(100.0, 40.0, 20.0, 43.17)
    uno = _decompose({"2024-Q1": f})
    dos = _decompose({"2024-Q1": f, "2024-Q2": f})
    assert round(dos["total"], 2) == round(2 * uno["total"], 2)


# --- C1c: decompose_cgi_imo_quarterly (mismo patrón .get(x, 0.0) que T02, por trimestre) ---

def _decompose_q(cgi_ts, alpha=0.5):
    return mm.decompose_cgi_imo_quarterly(cgi_ts, imb_alpha=alpha)


def test_t02b_trimestral_faltante_lanza_error():
    """H1 (invertido en C2.2): trimestre con solo RTA y VAB_pb lanza MissingDataError (antes s = 0)."""
    with pytest.raises(mm.MissingDataError) as exc:
        _decompose_q({"2024-Q1": {"RTA": 155.3, "VAB_pb": 358.5}})
    assert (exc.value.variable, exc.value.quarter) == ("EBE", "2024-Q1")


def test_t02c_trimestral_completo_alpha_05():
    """Trimestre completo con α = 0,5: v = RTA + α·IMB, s = EBE + (1−α)·IMB.

    Invertido por la ficha VBP (aprobada 2026-12-14): c ya no es el residuo VAB − v − s
    (antes c = −3,17, c_v = −0,063, p′ = 1,135). Como el VBP solo es anual, por trimestre
    c, c/v y p′ quedan en None; c sale de la capa de producción anual (bloque_anual_cgi).
    """
    (r,) = _decompose_q({"2024-Q1": _fila(100.0, 40.0, 20.0, 43.17)}, alpha=0.5)
    assert r == {
        "q": "2024-Q1", "c": None, "v": 50.0, "s": 53.17, "total": 100.0,
        "c_v": None, "s_v": 1.063, "p_prime": None,
    }


@pytest.mark.parametrize("falta", ["RTA", "EBE", "IMB", "VAB_pb"])
def test_t02d_trimestral_cada_faltante_lanza_error(falta):
    """H1 (invertido en C2.2): antes un trimestre vacío daba todo 0. Ahora cada variable faltante
    lanza MissingDataError con su nombre y su trimestre, en las dos funciones."""
    fila = _fila(100.0, 40.0, 20.0, 43.17)
    del fila[falta]
    for fn in (_decompose, _decompose_q):
        with pytest.raises(mm.MissingDataError) as exc:
            fn({"2024-Q2": fila})
        assert (exc.value.variable, exc.value.quarter) == (falta, "2024-Q2")


def test_t02e_caller_devuelve_none_y_warning():
    """C2.2: _compute_cgi_imo captura MissingDataError -> c/v/s None, serie trimestral vacía,
    motivo en warnings; build_app_b arma el payload sin romperse y sin NaN."""
    class DS(data_loader.DataSource):
        def cgi_imo_ts(self, period):
            return {"2024-Q1": {"RTA": 155.3, "VAB_pb": 358.5}}

        def cgi_imo_totals(self, sector="TOTAL"):
            return None

        def eph_metrics(self, period):
            return None

        def eph_quarterly(self, period):
            return []

    ds = DS(prefer_api=False)
    flows = ds.fiscal_flows("milei", "nominal")
    rep = mm._compute_cgi_imo("milei", "nominal", ds, flows, ds.timeseries("milei", "nominal"), 0.5)
    dec = rep["decomposition"]["destination"]
    assert (dec["c"], dec["v"], dec["s"], dec["total"]) == (None, None, None, None)
    assert rep["quarterly"] == []
    assert [r["value"] for r in rep["ratios"].values()] == [None, None, None]
    # C2.2b (revisión de Cristian): el warning lista todos los faltantes, no solo el primero
    assert rep["warnings"] == [{
        "fuente": "cgi_imo",
        "error": "CGI-IMO: falta EBE en 2024-Q1; falta IMB en 2024-Q1",
        "faltantes": [{"variable": "EBE", "trimestre": "2024-Q1"},
                      {"variable": "IMB", "trimestre": "2024-Q1"}],
    }]
    payload = payloads.build_app_b("milei", "nominal", rep, flows)
    kpis = {k["key"]: k["value"] for k in payload["kpis"]}
    assert (kpis["c"], kpis["v"], kpis["s"]) == (None, None, None)
    json.dumps(payload, allow_nan=False)


def test_t02f_sin_trimestres_lanza_error():
    """C2.2b (revisión de Cristian): sin ningún trimestre ya no devuelve c = v = s = 0."""
    for fn in (_decompose, _decompose_q):
        with pytest.raises(mm.MissingDataError) as exc:
            fn({})
        assert exc.value.missing == []
        assert str(exc.value) == "CGI-IMO: no hay trimestres"


def test_t02g_error_lista_todos_los_faltantes():
    """C2.2b (revisión de Cristian): el error enumera cada variable faltante en cada trimestre."""
    fila = {"RTA": 155.3, "VAB_pb": 358.5}
    for fn in (_decompose, _decompose_q):
        with pytest.raises(mm.MissingDataError) as exc:
            fn({"2024-Q1": fila, "2024-Q2": fila})
        assert exc.value.missing == [("EBE", "2024-Q1"), ("IMB", "2024-Q1"),
                                     ("EBE", "2024-Q2"), ("IMB", "2024-Q2")]
        assert str(exc.value) == ("CGI-IMO: falta EBE en 2 trimestres (2024-Q1 → 2024-Q2); "
                                  "falta IMB en 2 trimestres (2024-Q1 → 2024-Q2)")


def test_t02h_cgi_completa_no_publica_c_v_s_ni_cocientes():
    """Feedback de Pablo, punto 3 (H3, H6): con la CGI completa, c, v, s, s/v, c/v y p′ salen None con
    estado no_disponible; la serie trimestral modelada no se publica; la capa convencional sí, rotulada."""
    fila = {"RTA": 40.0, "IMB": 20.0, "EBE": 43.17, "VAB_pb": 100.0, "OINS": -3.17}

    class DS(data_loader.DataSource):
        def cgi_imo_ts(self, period):
            return {"2024-Q1": dict(fila), "2024-Q2": dict(fila)}

        def cgi_imo_totals(self, sector="TOTAL"):
            return None

        def eph_metrics(self, period):
            return None

        def eph_quarterly(self, period):
            return []

    ds = DS(prefer_api=False)
    flows = ds.fiscal_flows("milei", "nominal")
    rep = mm._compute_cgi_imo("milei", "nominal", ds, flows, ds.timeseries("milei", "nominal"), 0.5)
    dec = rep["decomposition"]["destination"]
    assert (dec["c"], dec["v"], dec["s"], dec["estado"]) == (None, None, None, "no_disponible")
    assert rep["quarterly"] == []
    assert {k: (r["value"], r["estado"]) for k, r in rep["ratios"].items()} == {
        k: (None, "no_disponible") for k in rep["ratios"]}
    conv = rep["convencional"]
    assert conv["trimestres"] == 2
    assert conv["rta"] == 40.0                                   # promedio, no suma (H2)
    assert conv["participacion_salarial"] == pytest.approx(0.40)
    assert conv["participacion_laboral_ajustada_alpha"] == pytest.approx(0.50)
    payload = payloads.build_app_b("milei", "nominal", rep, flows)
    kp = {k["key"]: k for k in payload["kpis"]}
    for clave in ("rate_of_surplus_value", "organic_composition", "rate_of_profit"):
        assert kp[clave]["value"] == "Not available"
    assert "not s" in kp["conv_ebe"]["label"]
    assert "does not exhaust c" in kp["conv_ci"]["label"]
    assert payload["matrix"]["kind"] == "convencional"
    assert {"c", "v", "s", "c_v"}.isdisjoint(payload["matrix"]["rows"][0])
    json.dumps(payload, allow_nan=False)


class _SinCGI(data_loader.DataSource):
    def cgi_imo_ts(self, period):
        return {}

    def cgi_imo_totals(self, sector="TOTAL"):
        return None

    def eph_metrics(self, period):
        return None

    def eph_quarterly(self, period):
        return []


def test_t16_sin_auto_no_cambia_de_fuente_en_silencio():
    """H4 (C7 parcial): sin CGI para el período, source=cgi_imo NO pasa a fiscal: la cuenta sale
    no disponible, con el motivo en warnings. Antes, auto y cgi_imo caían a fiscal sin aviso."""
    ds = _SinCGI(prefer_api=False)
    rep = mm.compute_all("kirchner", "nominal", ds, source="cgi_imo")
    assert rep["source_mode"] == "cgi_imo"
    assert rep["convencional"] is None
    assert rep["decomposition"]["destination"]["c"] is None
    assert any(w.get("fuente") == "cgi_imo" for w in rep["warnings"])
    payload = payloads.build_app_b("kirchner", "nominal", rep, ds.fiscal_flows("kirchner", "nominal"))
    assert payload["matrix"]["kind"] == "no_disponible"
    assert "sin pasar a flujos fiscales" in payload["matrix"]["nota"]
    json.dumps(payload, allow_nan=False)


def test_t16b_auto_rechazado_y_default_cgi():
    """H4: 'auto' ya no existe en el motor ni en el puente; el default es cgi_imo."""
    import inspect
    from python import serve
    with pytest.raises(ValueError):
        mm.compute_all("milei", "nominal", _SinCGI(prefer_api=False), source="auto")
    assert inspect.signature(mm.compute_all).parameters["source"].default == "cgi_imo"
    assert serve.parse_args(["--app", "b"]).source == "cgi_imo"
    with pytest.raises(SystemExit):
        serve.parse_args(["--app", "b", "--source", "auto"])


def test_t16c_fiscal_solo_si_se_pide():
    """La vista fiscal existe solo pedida explícitamente, y se rotula como flujos reclasificados."""
    rep = mm.compute_all("kirchner", "nominal", _SinCGI(prefer_api=False), source="fiscal")
    assert rep["source_mode"] == "fiscal"
    assert rep["cuenta"] == "flujos_fiscales_reclasificados"


def test_t17_sin_tarjetas_viejas_ni_descarga_en_vivo():
    """Regla 14 y definiciones únicas: App B ya no consulta cgi_imo_totals (bajaba el INDEC en vivo y
    mostraba otro trimestre con el mismo nombre). Tampoco queda la tarjeta «Data Source»."""
    class DS(_SinCGI):
        def cgi_imo_totals(self, sector="TOTAL"):
            raise AssertionError("App B no debe pedir cgi_imo_totals")
    ds = DS(prefer_api=False)
    rep = mm.compute_all("kirchner", "nominal", ds, source="cgi_imo")
    assert "cgi_imo" not in rep
    payload = payloads.build_app_b("kirchner", "nominal", rep, ds.fiscal_flows("kirchner", "nominal"))
    claves = {k["key"] for k in payload["kpis"]}
    assert claves.isdisjoint({"cgi_rta_pct", "cgi_ebe_pct", "cgi_imo_jobs", "source_mode"})


def test_t17b_indice_eph_sin_rellenos():
    """Regla 3: un trimestre sin EIR/PEA queda None (no 0, no la tasa de desempleo)."""
    filas = [{"q": "2024-Q1", "eir_sobre_pea": 40.0, "tasa_desempleo": 7.0},
             {"q": "2024-Q2", "tasa_desempleo": 8.0},
             {"q": "2024-Q3", "eir_sobre_pea": 44.0}]
    out = mm.reserve_army_eph(filas)
    assert [r["value"] for r in out] == [100.0, None, 110.0]
    assert out[1]["eph_raw"]["eir_total"] is None
    assert mm.reserve_army_eph([{"q": "2024-Q1", "tasa_desempleo": 7.0}]) == []


def test_t17c_cobertura_parcial_a_la_vista():
    """H4: con la CGI cubriendo parte del período, el payload lo dice y el subtítulo también."""
    fila = {"RTA": 40.0, "IMB": 20.0, "EBE": 43.17, "VAB_pb": 100.0, "OINS": -3.17}

    class DS(_SinCGI):
        def cgi_imo_ts(self, period):
            return {"2024-Q1": dict(fila)}
    ds = DS(prefer_api=False)
    rep = mm.compute_all("all", "nominal", ds, source="cgi_imo")
    payload = payloads.build_app_b("all", "nominal", rep, ds.fiscal_flows("all", "nominal"))
    assert payload["coverage"]["trimestres_cgi"] == 1
    assert payload["coverage"]["trimestres_periodo"] > 1
    sub = {k["key"]: k for k in payload["kpis"]}["conv_rta"]["formula"]
    assert "of the period that the CGI covers" in sub
