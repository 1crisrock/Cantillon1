"""Participaciones convencionales en % (python/participaciones.py): valores a mano, no copiados del motor."""
import pytest

from python.participaciones import participaciones


def _f(q, rta, imb, ebe, oins, vab):
    return {"q": q, "rta": rta, "imb": imb, "ebe": ebe, "oins": oins, "vab": vab}


# Trimestres de tamaño muy distinto: el cociente de sumas (47,5) no es el promedio simple (45,0).
DOS = [_f("2024-Q1", 40.0, 20.0, 43.0, -3.0, 100.0), _f("2024-Q2", 150.0, 60.0, 93.0, -3.0, 300.0)]


def test_trimestre_en_porcentaje_y_formato_q10():
    p = participaciones(DOS)["por_trimestre"]
    assert p[0] == {"trimestre": "2024-T1", "rta": 40.0, "imb": 20.0, "ebe": 43.0, "oins": -3.0}
    assert p[1]["rta"] == 50.0


def test_anio_y_periodo_dividen_sumas_no_promedian():
    r = participaciones(DOS)
    assert r["por_anio"][0]["rta"] == 47.5       # (40 + 150) / 400; el promedio simple daría 45,0
    assert r["periodo"]["rta"] == 47.5
    assert (r["periodo"]["desde"], r["periodo"]["hasta"], r["periodo"]["trimestres"]) == ("2024-T1", "2024-T2", 2)


def test_anio_incompleto_se_marca():
    assert participaciones(DOS)["por_anio"][0]["completo"] is False
    cuatro = [_f(f"2024-Q{i}", 40.0, 20.0, 43.0, -3.0, 100.0) for i in range(1, 5)]
    assert participaciones(cuatro)["por_anio"][0]["completo"] is True


def test_faltante_es_none_nunca_cero():
    filas = [dict(DOS[0]), dict(DOS[1], oins=None)]
    r = participaciones(filas)
    assert r["por_trimestre"][0]["oins"] == -3.0
    assert r["por_trimestre"][1]["oins"] is None
    assert r["por_anio"][0]["oins"] is None and r["periodo"]["oins"] is None
    assert r["periodo"]["rta"] == 47.5           # lo demás no se pierde


def test_sin_trimestres_es_error():
    with pytest.raises(ValueError):
        participaciones([])


def test_marxian_accounts_rotula_periodos_y_partes():
    """La tabla trae EBE/VAB e IMB/VAB en %, y cada tarjeta de la EPH dice a qué trimestres corresponde:
    las tasas son promedios; el desglose del EIR es solo del último trimestre."""
    import json
    import pathlib

    from python import serve
    p = serve.app_b("milei", "nominal")[0]
    fila = next(r for r in p["matrix"]["rows"] if r["q"] == "2024-Q1")
    assert (fila["ebe_pct"], fila["imb_pct"]) == (41.5, 16.1)      # 148.798 y 57.544 sobre 358.465
    kp = {k["key"]: k for k in p["kpis"]}
    assert kp["eph_desempleo"]["note"].startswith("average, 2024-Q1 to ")
    ultimo = p["reserveArmy"][-1]
    assert kp["eph_eir_flotante"]["note"] == f"{ultimo['q']} only (latest quarter)"
    congelado = json.loads((pathlib.Path(serve.__file__).parents[1] / "data/congelado/eph_aggregated.json").read_text(encoding="utf-8"))
    assert kp["eph_eir_flotante"]["value"] == congelado["quarters"][ultimo["q"]]["Desglose_EIR"]["Flotante_pct_del_EIR"]


def test_cuenta_indec_no_se_convierte_a_dolares():
    """El factor de USD (T ARS a B USD) aplicado a la CGI daba 1000 veces de más: con USD los montos quedan en pesos y se avisa."""
    from python import serve
    ars, usd = (serve.app_b("milei", m)[0] for m in ("nominal", "usd"))
    assert usd["sin_conversion_usd"] is True and "sin_conversion_usd" not in ars
    kp = [{k["key"]: (k["value"], k["unit"]) for k in p["kpis"]} for p in (ars, usd)]
    assert kp[0] == kp[1]
    assert kp[1]["conv_rta"][1] == "B ARS (INDEC)"
    assert usd["matrix"]["rows"] == ars["matrix"]["rows"] and usd["matrix"]["unit"] == ars["matrix"]["unit"]
