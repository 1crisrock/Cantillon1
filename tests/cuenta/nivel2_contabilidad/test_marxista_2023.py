"""Motor de c, v y s 2023: controles, pruebas negativas y que ningún monto llegue a la app."""
import copy
import json
import re
import subprocess
import sys
from dataclasses import replace
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RAIZ))
from python.cuenta import chequeos, marxista as m, publicacion  # noqa: E402


@pytest.fixture(scope="module")
def contrato():
    return m.cargar()


@pytest.fixture(scope="module")
def cuenta():
    return m.evaluar()


def test_todos_los_controles_del_motor_corren_y_pasan(contrato, cuenta):
    assert {c.id for c in cuenta.controles} == set(contrato["controles"]) - {"segundo_calculo_v"}
    assert all(c.ok for c in cuenta.controles)


def test_la_plusvalia_sale_de_dos_caminos(contrato, cuenta):
    assert list(cuenta.renglones) == contrato["renglones"] and len(cuenta.renglones) == 7      # ficha D5b
    assert abs(cuenta.s - sum(cuenta.renglones.values())) <= 1
    assert abs(cuenta.c + cuenta.v + cuenta.s - cuenta.valor_total) <= 1


def _bloquea(monkeypatch, nombre, cambio, control):
    original = getattr(m, nombre)
    monkeypatch.setattr(m, nombre, lambda *a, **k: cambio(original(*a, **k), *a))
    with pytest.raises(m.Bloqueado, match=control):
        m.evaluar()


def test_negativa_salarios_de_finanzas_dos_veces(monkeypatch):
    # El error real del 26-dic-2026: los salarios de bancos ya se pagan con el renglón de finanzas (ficha D5b).
    _bloquea(monkeypatch, "por_la_distribucion",
             lambda r, k, cgi, *_: {**r, "salarios_improductivos": r["salarios_improductivos"] + cgi("RTA", "J")}, "dos_formulas")


def test_negativa_otros_impuestos_dos_veces(monkeypatch, contrato):
    # Ficha D3: los OINS ya están dentro del valor agregado; sumarlos aparte los repite.
    oins = m.Cgi(contrato)("OINS", "D")
    _bloquea(monkeypatch, "por_la_produccion", lambda s, *_: s + oins, "dos_formulas")


@pytest.mark.parametrize("renglon", ["insumos_comercio", "cuentapropistas_comercio", "cuentapropistas_productivas"])
def test_negativa_olvidar_un_renglon(monkeypatch, renglon):
    _bloquea(monkeypatch, "por_la_distribucion", lambda r, *_: {**r, renglon: 0.0}, "dos_formulas")


def test_negativa_depreciacion_restada_tambien_del_ingreso_mixto(monkeypatch):
    # Ficha D4b: se resta una sola vez.
    _bloquea(monkeypatch, "por_la_distribucion",
             lambda r, *_: {**r, "cuentapropistas_productivas": r["cuentapropistas_productivas"] * 0.8}, "dos_formulas")


@pytest.mark.parametrize("cambio", [
    lambda k: k["ramas_cou"]["J"].remove("66"),                                  # falta una rama
    lambda k: k["ramas_cou"]["A"].append("66"),                                  # una rama dos veces
])
def test_negativa_cobertura_de_ramas(contrato, cambio):
    k = copy.deepcopy(contrato)
    cambio(k)
    with pytest.raises(m.Bloqueado, match="una sola vez"):
        m.evaluar(k)


def test_negativa_rama_del_cou_en_otra_letra(contrato):
    k = copy.deepcopy(contrato)
    k["ramas_cou"]["J"].remove("67")
    k["ramas_cou"]["K"].append("67")
    with pytest.raises(m.Bloqueado, match="ramas_cou_cgi"):
        m.evaluar(k)


def test_tope_de_cuentapropistas(cuenta):
    # Fichas D1b y D4b: por rama y sobre el ingreso mixto bruto.
    con_tope = [r for r, x in cuenta.v_ramas.items() if x["equivalente"] > x["imb"]]
    assert con_tope
    for r, x in cuenta.v_ramas.items():
        assert x["equivalente_con_tope"] == min(x["equivalente"], x["imb"]), r


def test_d2b_solo_a_asalariados(cuenta):
    personal = m._personal()
    for r, x in cuenta.v_ramas.items():
        assert personal[r]["asalariados_d2b"] <= personal[r]["cuentapropistas_d2"], r
        assert x["cuentapropistas"] == pytest.approx(x["equivalente_con_tope"] * personal[r]["cuentapropistas_d2"])


def test_ramas_improductivas_afuera_de_v(cuenta):
    assert set(cuenta.v_ramas) == {*"ABCDEFHIO", "M_privada", "N_privada", "SW", "G_rep"}      # ficha D2


def test_celda_vacia_es_error_y_no_cero(contrato):
    cou = m.Cou(contrato)
    with pytest.raises(m.FuenteError):
        m._celda(cou.h, 0, 5)


def test_proporciones_salen_de_la_eph_congelada():
    r = subprocess.run([sys.executable, "scripts/personal_produccion_2023.py"], cwd=RAIZ, capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr


def test_segundo_calculo_dentro_de_la_tolerancia(contrato, cuenta):
    c = chequeos.segundo_calculo(cuenta, contrato)
    assert c.tolerancia == 2 and c.ok
    assert not chequeos.segundo_calculo(replace(cuenta, v=cuenta.v * 1.05), contrato).ok


def test_segundo_calculo_se_reproduce(tmp_path, contrato):
    pytest.importorskip("pandas")
    salida = tmp_path / "r.json"
    subprocess.run([sys.executable, "scripts/segundo_calculo_v_2023.py", "data/congelado", str(salida)], cwd=RAIZ, check=True, capture_output=True)
    nuevo, guardado = json.loads(salida.read_text()), json.loads(chequeos.SEGUNDO_CALCULO.read_text(encoding="utf-8"))["v_sobre_rta_total"]
    cgi = m.Cgi(contrato)
    total = sum(cgi("RTA", x) for x in contrato["ramas_cou"])
    assert set(nuevo["por_rama"]) == set(guardado)
    for r, x in nuevo["por_rama"].items():
        for k in ("asalariados", "cuentapropistas"):
            assert x[f"v_{k}"] / total == pytest.approx(guardado[r][k], abs=1e-7), (r, k)


def test_cib_cierra_el_hito_b_sin_sacar_el_rotulo():
    """Ficha CIB: el Hito B se cierra con salvedad. La cuenta sigue sin validar y la app dice que la revisión humana es parcial."""
    k = m.cargar()
    assert k["validacion"]["estado"] == "sin_validar" and "ficha CIB" in k["validacion"]["motivo"]
    assert "99; ficha CIB" in next(x["texto"] for x in k["convenciones"] if x["id"] == "eph")
    assert all("ficha CIB" in x for x in k["abiertas"])
    textos = (RAIZ / "lib/textos/cuenta2023.js").read_text(encoding="utf-8")
    for aviso in ("el resto no tiene revisión humana. No lo cites", "the rest has had no human review. Do not cite"):
        assert aviso in textos


def test_chequeos_no_publica_montos(cuenta):
    salida = subprocess.run([sys.executable, "-m", "python.cuenta.chequeos"], cwd=RAIZ, capture_output=True, text=True, check=True).stdout
    doc = json.loads(salida)
    assert doc["estado"] == "ok" and doc["validacion"] == "sin_validar"
    # La ficha VAL valida la cuenta convencional de 2024-T1, no la de 2023: la revisión humana sigue pendiente (IMD-18).
    assert [x["id"] for x in doc["pendientes"]] == ["revision_humana"]
    assert {c["id"] for c in doc["controles"]} == set(m.cargar()["controles"])
    # Solo pueden aparecer diferencias dentro de la tolerancia, las tolerancias y el año: ningún monto ni tasa.
    def numeros(x):
        if isinstance(x, dict):
            x = list(x.values())
        if isinstance(x, list):
            return [n for y in x for n in numeros(y)]
        return [x] if isinstance(x, (int, float)) else []
    assert doc.pop("periodo") == 2023
    assert numeros(doc) and max(abs(x) for x in numeros(doc)) <= 2
    assert not re.search(r"\d{5}", json.dumps(doc))


def test_solo_chequeos_y_publicacion_usan_el_motor_marxista():
    r = subprocess.run(["grep", "-rlE", "marxista", "--include=*.py", "--include=*.js", "python", "scripts", "app", "lib"],
                       cwd=RAIZ, capture_output=True, text=True).stdout.split()
    importan = {f for f in r if re.search(r"(import marxista|cuenta\.marxista|import .*\bmarxista\b)", (RAIZ / f).read_text(encoding="utf-8"))}
    assert importan == {"python/cuenta/chequeos.py", "python/cuenta/publicacion.py"}


def test_sensibilidades_mueven_en_el_sentido_esperado(contrato, cuenta):
    x = m.sensibilidades(cuenta, contrato)
    total = cuenta.v + cuenta.s
    assert x["sin_patrones"][0] < cuenta.v and sum(x["sin_patrones"]) == pytest.approx(total)              # LV, duda 2
    v, s = x["cuentapropistas_aparte"]                                                                     # D1b, opción B
    assert v == pytest.approx(sum(r["asalariados"] for r in cuenta.v_ramas.values()))
    assert total - v - s == pytest.approx(sum(r["imb"] for r in cuenta.v_ramas.values()))
    assert x["publicas"][0] > cuenta.v and sum(x["publicas"]) > total                                      # D2, punto 2
    dep = m.depreciacion(contrato, m.Cou(contrato), True)
    assert x["maquinaria"][0] == cuenta.v and x["maquinaria"][1] < cuenta.s                                # D4, punto 3
    assert sum(dep.values()) > sum(m.depreciacion(contrato, m.Cou(contrato)).values())


def test_publicacion_experimental_y_con_rango(cuenta):
    d = publicacion.publicar()
    assert d["estado"] == "experimental"                                                                   # ficha PUB
    assert (d["c"], d["v"], d["s"]) == tuple(round(x / 1e6, 1) for x in (cuenta.c, cuenta.v, cuenta.s))
    assert d["tasa_plusvalia_pct"] % 10 == 0 and len(d["renglones"]) == 7
    assert {x["id"] for x in d["variantes"]} == {"sin_patrones", "cuentapropistas_aparte", "publicas", "maquinaria", "segundo_calculo"}
    assert not {"tasa_ganancia", "composicion_capital"} & set(d)


@pytest.mark.parametrize("informe", [{"estado": "falla"}, {"estado": "error"}])
def test_si_un_control_falla_no_se_publica_ningun_valor(monkeypatch, informe):
    monkeypatch.setattr(chequeos, "informe", lambda: informe)
    assert publicacion.publicar() == {"periodo": 2023, "estado": "no_disponible", "unidad": "billones_ars"}


def test_excedente_por_rama(contrato, cuenta):
    # Ficha DR.
    filas = {f["id"]: f for f in m.excedente_por_rama(cuenta, contrato)}
    assert set(filas) == {*"ACDEFHIO", "M_privada", "N_privada", "otras"}                                  # ni comercio ni finanzas
    assert [r for r, f in filas.items() if f["excedente"][0] != f["excedente"][1]] == ["A"]                # solo el agro va como rango
    cou, v = m.Cou(contrato), cuenta.v
    sin_agro = sum(f["excedente"][0] for r, f in filas.items() if r != "A")
    x = cuenta.v_ramas["A"]
    agro = cou.suma("VAB", contrato["ramas_cou"]["A"]) - x["asalariados"] - x["cuentapropistas"]
    assert sin_agro + agro == pytest.approx(cou.suma("VAB", m.ramas_productivas(contrato)) - v)            # las partes suman el total
    assert filas["A"]["excedente"][0] < agro < filas["A"]["excedente"][1]
    assert all(set(f) == {"id", "excedente", "por_peso_de_v"} for f in filas.values())                     # nada llamado «tasa»


def test_otros_metodos(contrato, cuenta):
    # Ficha MT.
    x, cgi, cou = m.otros_metodos(cuenta, contrato), m.Cgi(contrato), m.Cou(contrato)
    assert x["shaikh_tonak"]["pais"] == (cuenta.v, cuenta.s)
    assert set(x["inigo_carrera"]) == {"industria"}                                                        # el método no cubre todo el país
    letras, desgaste = contrato["ramas_cou"], sum(m._desgaste(contrato)[0].values())
    v, s = x["maito"]["pais"]
    # Por resta desde el producto, como en el anexo de Maito: VAB menos salarios, desgaste e impuestos netos a la producción.
    assert v + s == pytest.approx(sum(cgi("VAB", r) - cgi("OINS", r) for r in letras) - desgaste, abs=1)
    # En la industria, el mismo valor agregado neto en los tres; Maito además resta los impuestos netos a la producción.
    neto = cgi("VAB", "D") - m.desgaste_industria(contrato, cou)
    assert sum(x["shaikh_tonak"]["industria"]) == pytest.approx(neto) == pytest.approx(sum(x["inigo_carrera"]["industria"]))
    assert sum(x["maito"]["industria"]) == pytest.approx(neto - cgi("OINS", "D"))
    assert x["shaikh_tonak"]["industria"][0] < x["maito"]["industria"][0] < x["inigo_carrera"]["industria"][0]


def test_inigo_carrera_reproduce_el_cociente_publicado(contrato, cuenta):
    # Caligaris y otros (2025), cuadro 2, p. 39, industria 2023: VAB 101.712, capital fijo consumido 14.961, salarios 45.419, plusvalor 41.331.
    # Con su proporción de desgaste, los datos congelados tienen que dar casi lo mismo: prueba la regla de los salarios.
    v = m.otros_metodos(cuenta, contrato)["inigo_carrera"]["industria"][0]
    s = m.Cgi(contrato)("VAB", "D") * (1 - 14961 / 101712) - v
    assert s / v == pytest.approx(41331 / 45419, abs=0.02)


def test_metodos_publicados_sin_ambitos_inventados(cuenta):
    filas = {f["id"]: f for f in publicacion.publicar()["metodos"]}
    assert list(filas) == ["shaikh_tonak", "maito", "inigo_carrera"]
    assert "pais" not in filas["inigo_carrera"]                                                            # ausente: ni 0 ni estimado
    assert filas["shaikh_tonak"]["pais"] == publicacion.publicar()["tasa_plusvalia_pct"]


def test_capital_de_la_industria(contrato):
    # Ficha TG. El stock de 2004 es el de Coremberg (2009, CEPAL), cuadro A.12, de donde parte la serie.
    d = json.loads((m.CONGELADO / "capital_industria.json").read_text(encoding="utf-8"))
    assert d["stock_neto_millones_de_pesos_de_2004"]["2004"] == 139673
    # 2023, a mano: producción (Cuadro 1) 390.072 / 328.865 y uso de la capacidad 787,0 / 668,3 (suma de doce meses).
    assert m._capital_industria_2004(contrato) == pytest.approx(191869 * (390072 / 328864.6) / (787.0 / 668.3), rel=1e-5)


def test_ganancia_industria(contrato, cuenta):
    # Ficha TG.
    g = m.ganancia_industria(cuenta, contrato)
    v, s = m.otros_metodos(cuenta, contrato)["inigo_carrera"]["industria"]
    insumos = m.Cgi(contrato)
    assert g["ganancia"] == s
    assert g["capital_circulante"] * 6.6 == pytest.approx(m.Cou(contrato).suma("Total", contrato["ramas_cou"]["D"]) + v)
    assert insumos("VAB", "D") > v
    t = g["tasa_pct"]
    assert t["construcciones"] < t["medio"] < t["equipos"]
    # Orden de magnitud contra una publicación: stock / valor agregado de Caligaris y otros (2025), cuadro 2, 2023 = 1,62.
    f = {x: y / insumos("VAB", "D") for x, y in g["capital_fijo"].items()}
    assert f["equipos"] < 164926 / 101712 < f["construcciones"]


def test_ganancia_se_publica_solo_como_rango():
    g = publicacion.publicar()["ganancia_industria"]
    assert set(g) == {"tasa_pct", "ganancia", "capital_circulante", "capital_fijo"}                        # sin valor central
    assert g["tasa_pct"][0] < g["tasa_pct"][1] and all(x % 10 == 0 for x in g["tasa_pct"])
