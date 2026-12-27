"""App B, python/marxian_metrics.py (T01, T02, T03, T16, T17). Invertidos en C10: el módulo ya no descompone el VAB en c, v y s.

La cuenta sale del motor (python/cuenta); acá se controla que el período se promedie bien, que nada se rellene y que c, v, s no aparezcan.
"""
import json

import pytest

from python import data_loader, payloads
from python import marxian_metrics as mm


def _fila(vab, rta, imb, ebe, oins=-3.17):
    return {"RTA": rta, "IMB": imb, "EBE": ebe, "VAB_pb": vab, "OTROS_IMP": oins}


COMPLETA = _fila(100.0, 40.0, 20.0, 43.17)


def _ds(ts):
    class DS(_SinCGI):
        def cgi_imo_ts(self, period):
            return {q: dict(f) for q, f in ts.items()}
    return DS(prefer_api=False)


def test_t01_no_hay_c_como_residuo():
    """H3 (invertido en C10): la descomposición del VAB en c, v, s se eliminó del código; c, v, s salen no_disponible."""
    for nombre in ("decompose_cgi_imo", "decompose_cgi_imo_quarterly", "bloque_anual_cgi", "quarterly_decomposition"):
        assert not hasattr(mm, nombre), nombre
    dec = mm.compute_all("milei", "nominal", _ds({"2024-Q1": COMPLETA}))["decomposition"]["destination"]
    assert (dec["c"], dec["v"], dec["s"], dec["estado"]) == (None, None, None, "no_disponible")


@pytest.mark.parametrize("falta", mm.CGI_VARS)
def test_t02_cada_faltante_lanza_error(falta):
    """H1: una variable que falta es un error con su nombre y su trimestre; nunca 0."""
    fila = dict(COMPLETA)
    del fila[falta]
    with pytest.raises(mm.MissingDataError) as exc:
        mm.bloque_convencional({"2024-Q2": fila}, None)
    assert (exc.value.variable, exc.value.quarter) == (falta, "2024-Q2")


def test_t02e_sin_datos_completos_no_hay_cuenta_y_se_avisa():
    """C2.2: el motivo va a warnings, con todos los faltantes, y la pantalla se arma sin cuenta y sin NaN."""
    ds = _ds({"2024-Q1": {"RTA": 155.3, "VAB_pb": 358.5}})
    rep = mm.compute_all("milei", "nominal", ds)
    assert rep["convencional"] is None
    assert [r["value"] for r in rep["ratios"].values()] == [None, None, None]
    aviso = next(w for w in rep["warnings"] if w["fuente"] == "cgi_imo")
    assert [f["variable"] for f in aviso["faltantes"]] == ["EBE", "IMB", "OTROS_IMP"]
    payload = payloads.build_app_b("milei", "nominal", rep, ds.fiscal_flows("milei", "nominal"))
    kpis = {k["key"]: k["value"] for k in payload["kpis"]}
    assert (kpis["c"], kpis["v"], kpis["s"]) == (None, None, None) and "conv_rta" not in kpis
    json.dumps(payload, allow_nan=False)


def test_t02f_sin_trimestres_lanza_error():
    with pytest.raises(mm.MissingDataError) as exc:
        mm.bloque_convencional({}, None)
    assert exc.value.missing == [] and str(exc.value) == "CGI-IMO: no hay trimestres"


def test_t02g_error_lista_todos_los_faltantes():
    fila = {"RTA": 155.3, "VAB_pb": 358.5, "OTROS_IMP": 1.0}
    with pytest.raises(mm.MissingDataError) as exc:
        mm.bloque_convencional({"2024-Q1": fila, "2024-Q2": fila}, None)
    assert exc.value.missing == [("EBE", "2024-Q1"), ("IMB", "2024-Q1"), ("EBE", "2024-Q2"), ("IMB", "2024-Q2")]
    assert str(exc.value) == ("CGI-IMO: falta EBE en 2 trimestres (2024-Q1 → 2024-Q2); "
                              "falta IMB en 2 trimestres (2024-Q1 → 2024-Q2)")


def test_t03_los_niveles_son_promedios_y_no_sumas():
    """H2 (invertido): dos trimestres iguales dan el mismo nivel, porque los valores ya están anualizados."""
    uno = mm.bloque_convencional({"2024-Q1": COMPLETA}, None)
    dos = mm.bloque_convencional({"2024-Q1": COMPLETA, "2024-Q2": COMPLETA}, None)
    for k in ("rta", "imb", "ebe", "vab", "participacion_salarial"):
        assert dos[k] == uno[k], k
    assert uno["rta"] == 40.0 and uno["participacion_salarial"] == 0.4


def test_t02h_la_pantalla_trae_la_capa_convencional_y_nada_mas():
    """Feedback de Pablo, punto 3: referencias rotuladas, sin c, v, s ni cocientes. Sin participación con α (ficha Q9, C10)."""
    ds = _ds({"2024-Q1": COMPLETA, "2024-Q2": COMPLETA})
    rep = mm.compute_all("milei", "nominal", ds)
    assert {k: (r["value"], r["estado"]) for k, r in rep["ratios"].items()} == {k: (None, "no_disponible") for k in rep["ratios"]}
    payload = payloads.build_app_b("milei", "nominal", rep, ds.fiscal_flows("milei", "nominal"))
    kp = {k["key"]: k for k in payload["kpis"]}
    for clave in ("rate_of_surplus_value", "organic_composition", "rate_of_profit"):
        assert kp[clave]["value"] == "Not available"
    assert "conv_part_ajust" not in kp and "alpha" not in rep["convencional"]
    assert "not s" in kp["conv_ebe"]["label"] and "does not exhaust c" in kp["conv_ci"]["label"]
    assert payload["matrix"]["kind"] == "convencional"
    assert {"c", "v", "s", "c_v"}.isdisjoint(payload["matrix"]["rows"][0])
    json.dumps(payload, allow_nan=False)


def test_h20_el_sankey_fiscal_solo_sale_en_la_vista_fiscal():
    """H20 (invertido): con la CGI, los flujos fiscales salían divididos por 1000. Ahora no salen; en la vista fiscal, sin escalar."""
    ds = _ds({"2024-Q1": COMPLETA})
    flujos = ds.fiscal_flows("milei", "nominal")
    cgi = payloads.build_app_b("milei", "nominal", mm.compute_all("milei", "nominal", ds), flujos)
    fiscal = payloads.build_app_b("milei", "nominal", mm.compute_all("milei", "nominal", ds, source="fiscal"), flujos)
    assert cgi["sankey"] is None
    assert [x["value"] for x in fiscal["sankey"]["links"]] == [round(x["value"], 2) for x in flujos["sources"]]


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
    fila = {"RTA": 40.0, "IMB": 20.0, "EBE": 43.17, "VAB_pb": 100.0, "OTROS_IMP": -3.17}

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
