#!/usr/bin/env python3
"""Segundo cálculo (independiente) del capital variable v. Argentina, 2023 anual.

    v = Σ_j RTA_j · p_j  +  Σ_j min( (RTA_j / HA_j) · HNA_j , IMB_j ) · q_j

  j    ramas productivas (ficha D2)
  RTA  remuneración al trabajo asalariado, con contribuciones (ficha D6)
  HA   horas asalariadas (registradas + no registradas); HNA: horas no asalariadas
  IMB  ingreso mixto bruto: tope del salario equivalente (fichas D1a, D1b y D4b)
  p    parte de la masa salarial que es personal de producción (D2b, condiciones 1 a 4)
  q    parte de las horas no asalariadas que es producción (D2b, solo condición 1)

Uso:  python3 -I segundo_calculo_v_2023.py CARPETA_DATOS [SALIDA.json]
Los zip se leen en memoria: no se descomprime nada a disco.
"""
import json
import sys
import zipfile
from pathlib import Path

import pandas as pd
import xlrd

ANIO = 2023

# ---------------------------------------------------------------- 1. ramas
# Aperturas que se calculan y fila de la CGI de la que salen. En M y N, la fila privada.
FILAS_CGI = {"A": 10, "B": 11, "C": 12, "D": 13, "E": 14, "F": 15, "G": 16, "H": 17, "I": 18,
             "K": 20, "M_priv": 24, "N_priv": 27, "O": 28}
ROTULO_CGI = {"M_priv": "Enseñanza privada", "N_priv": "Servicios sociales y de salud privados"}
# Aperturas que la CGI no publica: se separan de su letra.
MADRE = {"G_rep": "G", "K_software": "K"}
RAMAS = ["A", "B", "C", "D", "E", "F", "G_rep", "H", "I", "K_software", "M_priv", "N_priv", "O"]

# CAES-Mercosur 1.0 (EPH, basada en CIIU Rev. 4) -> letra de la CGI (CIIU Rev. 3).
# Primero se busca la clase (4 dígitos); si no está, la división (2 dígitos).
CLASE_CAES = {
    "9501": "K_software",   # reparación de equipos informáticos: división 72 en la Rev. 3
    "9502": "G_rep", "9503": "G_rep",
    "8102": "A",            # jardinería y paisajismo: grupo 014 de la Rev. 3
}


def _rango(desde, hasta, letra):
    return {f"{i:02d}": letra for i in range(desde, hasta + 1)}


DIVISION_CAES = {
    **_rango(1, 2, "A"), "03": "B", **_rango(5, 9, "C"),
    **_rango(10, 33, "D"),                    # incluye 33, reparación de maquinaria (Rev. 3: industria)
    "35": "E", "36": "E",
    **_rango(37, 39, "O"),                    # cloacas y residuos: división 90 de la Rev. 3
    "40": "F", "45": "G", "48": "G", **_rango(49, 53, "I"), "55": "H", "56": "H",
    "58": "D",                                # edición: división 22 de la Rev. 3
    "59": "O", "60": "O",                     # cine, radio y TV: división 92
    "61": "I",                                # telecomunicaciones: división 64
    "62": "K_software", "63": "K_software",   # programación, datos y portales: división 72
    **_rango(64, 66, "J"),
    **_rango(68, 74, "K"), "75": "N",         # veterinaria: grupo 852
    "77": "K", "78": "K", "79": "I",          # agencias de viaje: grupo 634
    **_rango(80, 82, "K"), "83": "L", "84": "L", "85": "M", **_rango(86, 88, "N"),
    **_rango(90, 94, "O"), "95": "G_rep", "96": "O", "97": "P", "98": "P",
}

# -------------------------------------------------------- 2. personal de producción
CONDICION_1 = {"00", "01", "02", "03", "04", "05", "06", "07", "10", "11", "20", "30", "31", "32", "33"}

BASE = dict(
    prop_cp="horas_propias",    # horas_propias | ingreso_propio | asalariados_punto1
    cat_cp=("1", "2", "4"),     # patrones, cuenta propia, familiares: el «no asalariado» de la CGI
    peso_asal="masa",           # masa | personas | horas | masa_bruta
    trimestres="cgi",           # cgi (cada trimestre pesa según la CGI) | acumulado
    tope="anual",               # anual | trimestral
    orden_tope="antes",         # antes | despues (de aplicar la parte de producción)
    tope_nivel="apertura",      # apertura | letra
    apertura="eph",             # eph | cou
    clases={},                  # cambios a CLASE_CAES
    otro_tipo_privado=True, estatal_en_O=True, sin_G_rep=False,
)


# ---------------------------------------------------------------- 3. lectura
def leer_cgi(carpeta):
    """{variable: {rama: [T1, T2, T3, T4, Total]}} de 2023."""
    libro = xlrd.open_workbook(str(carpeta / "serie_cgi_10_26.xls"))
    cgi = {}
    for var, hoja in {"RTA": "RTA", "IMB": "IBM", "VAB": "VAB_pb", "HAR": "Horas AR",
                      "HANR": "Horas ANR", "HNA": "Horas NA", "HT": "Horas"}.items():
        h = libro.sheet_by_name(hoja)
        col = [c for c in range(h.ncols) if str(h.cell_value(2, c)).startswith(str(ANIO))]
        assert len(col) == 1 and h.cell_value(3, col[0] + 4) == "Total", hoja
        cols = range(col[0], col[0] + 5)

        def fila(r):
            vals = [h.cell_value(r, c) for c in cols]
            # «///» = no corresponde = cero estructural (ficha NC). Un vacío es un error.
            vals = [0.0 if v == "///" else v for v in vals]
            assert all(isinstance(v, float) for v in vals), (hoja, r, vals)
            return vals

        cgi[var] = {}
        for rama, r in FILAS_CGI.items():
            if rama in ROTULO_CGI:
                assert ROTULO_CGI[rama] in str(h.cell_value(r, 1)), (hoja, rama)
            else:
                assert str(h.cell_value(r, 0)).strip() == rama, (hoja, rama)
            cgi[var][rama] = fila(r)
        # Control: las letras suman el total general de la hoja.
        letras = [fila(r) for r in (*range(10, 23), 25, 28, 29)]
        sin_distribuir = [0.0] * 5
        if var in ("RTA", "IMB", "VAB"):
            sin_distribuir = fila(30)
        total = fila(6)
        for i in range(5):
            suma = sum(x[i] for x in letras) + sin_distribuir[i]
            assert abs(suma / total[i] - 1) < 1e-5, (hoja, i, suma, total[i])
    cgi["HA"] = {j: [a + b for a, b in zip(cgi["HAR"][j], cgi["HANR"][j])] for j in FILAS_CGI}
    for j in FILAS_CGI:
        # Controles: el Total anual es el promedio de los trimestres (que están anualizados)
        # y las horas de las tres categorías suman las horas totales.
        for var in ("RTA", "IMB", "HA", "HNA"):
            x = cgi[var][j]
            assert abs(sum(x[:4]) / 4 - x[4]) <= 1e-3 * abs(x[4]) + 1, (var, j)
        assert abs(cgi["HA"][j][4] + cgi["HNA"][j][4] - cgi["HT"][j][4]) < 1, j
        assert cgi["IMB"][j][4] >= 0 and cgi["HA"][j][4] > 0, j   # sin casos límite (ficha Q8)
    return cgi


def leer_cou(carpeta):
    """VAB a precios básicos por columna del COU 2023 (matriz de utilización)."""
    h = xlrd.open_workbook(str(carpeta / "sh_cou_2023_06_26.xls")).sheet_by_name("Mat_Ut_pc_2023")
    fila = [r for r in range(h.nrows) if h.cell_value(r, 1) == "VAB"][0]
    codigo = {str(h.cell_value(4, c)).strip(): h.cell_value(fila, c) for c in range(2, 109)}
    k = sum(codigo[x] for x in ("701 A", "701 B", "702.0", "71.0", "72.0", "73 PR", "73 PU", "74.0"))
    g = sum(codigo[x] for x in ("502.0", "51.0", "521/5", "526.0"))
    return {"K_total": k, "K_vivienda": codigo["701 A"], "K_software": codigo["72.0"],
            "G_total": g, "G_rep": codigo["526.0"]}


CAMPOS = ["ANO4", "TRIMESTRE", "ESTADO", "CAT_OCUP", "PP04A", "PP04B_COD", "PP04D_COD", "PP3E_TOT",
          "P21", "PONDERA", "PONDIIO", "PP07H"]


def leer_eph(carpeta):
    partes = []
    for t in (1, 2, 3, 4):
        with zipfile.ZipFile(carpeta / f"EPH_usu_{t}_Trim_{ANIO}_txt.zip") as z:
            nombre = [n for n in z.namelist() if "individual" in n]
            assert len(nombre) == 1
            with z.open(nombre[0]) as f:
                d = pd.read_csv(f, sep=";", dtype=str, encoding="latin1", usecols=CAMPOS)
        assert set(d.ANO4) == {str(ANIO)} and set(d.TRIMESTRE) == {str(t)}, nombre
        partes.append(d)
    d = pd.concat(partes, ignore_index=True)
    d = d[d.ESTADO == "1"].copy()                      # personas ocupadas
    d["t"] = d.TRIMESTRE.astype(int) - 1
    for c in ("PP3E_TOT", "P21", "PONDERA", "PONDIIO"):
        d[c] = pd.to_numeric(d[c].str.replace(",", "."))
    # Los códigos perdieron ceros a la izquierda. Actividad: 1 o 2 cifras = división; 3 o 4 = clase.
    act = d.PP04B_COD.str.strip()
    corto = act.str.len() <= 2
    d["clase"] = act.where(corto, act.str.zfill(4)).where(~corto, act.str.zfill(2))
    # Ocupación: 4 cifras = falta el cero de los grupos 00 a 07.
    ocu = d.PP04D_COD.str.strip()
    d["ocu"] = ocu.str.zfill(5)
    # Sin dato de ocupación (99999 y códigos sueltos): fuera del numerador y del denominador.
    d = d[(ocu.str.len() >= 4) & (d.ocu.str[:2] != "99")].copy()
    d["cond1"] = ~d.ocu.str[:2].isin(CONDICION_1)
    d["cond234"] = ~d.ocu.str[2].isin(["0", "2"]) & ~d.ocu.str[:2].isin(["47", "36"])
    d["horas"] = d.PP3E_TOT.where(d.PP3E_TOT < 999) * d.PONDERA
    d["ingreso"] = d.P21.where(d.P21 > 0) * d.PONDIIO  # P21 = -9 es no respuesta (PONDIIO = 0)
    return d


def asignar_rama(d, o):
    clases = {**CLASE_CAES, **o["clases"]}
    rama = d.clase.map(clases).fillna(d.clase.str[:2].map(DIVISION_CAES))
    publico = d.PP04A == "1" if o["otro_tipo_privado"] else d.PP04A != "2"
    rama = rama.mask(rama.isin(["M", "N"]) & publico, "publica")
    rama = rama.mask(rama.isin(["M", "N"]), rama + "_priv")
    if not o["estatal_en_O"]:
        rama = rama.mask((rama == "O") & (d.PP04A == "1"), "estatal")
    return rama


# ---------------------------------------------------------------- 4. cálculo
def cociente(num, den, valores_t, modo):
    """Σ_t w_t · (num_t / den_t). Cada trimestre pesa según el valor de la CGI de ese trimestre;
    así la inflación no hace que la muestra del cuarto trimestre pese de más o de menos."""
    if modo == "acumulado":
        return num.sum() / den.sum()
    arriba = abajo = 0.0
    for t in range(4):
        if den.get(t, 0) > 0:
            arriba += valores_t[t] * num.get(t, 0) / den[t]
            abajo += valores_t[t]
    return arriba / abajo


def calcular(cgi, cou, d, **cambios):
    o = {**BASE, **cambios}
    d = d.assign(rama=asignar_rama(d, o))
    asal = d[d.CAT_OCUP == "3"]
    indep = d[d.CAT_OCUP.isin(o["cat_cp"])]
    todos_indep = d[d.CAT_OCUP.isin(["1", "2", "4"])]
    peso = {"masa": asal.ingreso, "personas": asal.PONDERA, "horas": asal.horas,
            # Costo laboral aproximado: neto/0,83 (aportes) x 1,25 (contribuciones) si es registrado.
            "masa_bruta": asal.ingreso * (asal.PP07H == "1").map({True: 1.25 / 0.83, False: 1.0})}
    asal = asal.assign(w=peso[o["peso_asal"]])
    asal = asal[asal.w > 0]
    indep = indep.assign(w=indep.ingreso if o["prop_cp"] == "ingreso_propio" else indep.horas)
    indep = indep[indep.w > 0]

    def por_t(tabla, mascara, columna):
        return tabla[mascara].groupby("t")[columna].sum()

    salida = {}
    for j in RAMAS:
        letra = MADRE.get(j, j)
        x = {v: list(cgi[v][letra]) for v in ("RTA", "HA", "HNA", "IMB")}
        parte = dict.fromkeys(x, 1.0)
        if j in MADRE:
            # Parte de la apertura en su letra, para cada insumo.
            de_letra = {letra, *(a for a, m in MADRE.items() if m == letra)}
            a_l, i_l = asal[asal.rama.isin(de_letra)], todos_indep[todos_indep.rama.isin(de_letra)]
            col = "ingreso" if o["peso_asal"] != "masa_bruta" else "w"
            for v, tab, c in (("RTA", a_l, col), ("HA", a_l, "horas"),
                              ("HNA", i_l, "horas"), ("IMB", i_l, "ingreso")):
                parte[v] = cociente(por_t(tab, tab.rama == j, c), por_t(tab, tab.rama == tab.rama, c),
                                    x[v], o["trimestres"])
            if o["apertura"] == "cou":
                # Mismo cociente RTA/VAB e IMB/VAB que la letra (sin la vivienda propia, que no paga salarios).
                parte["RTA"] = parte["IMB"] = cou[j] / (cou[f"{letra}_total"] - cou.get(f"{letra}_vivienda", 0))
            if o["sin_G_rep"] and j == "G_rep":
                parte = dict.fromkeys(x, 0.0)
        letra_total = x
        x = {v: [parte[v] * n for n in x[v]] for v in x}

        a = asal[asal.rama == j]
        i = indep[indep.rama == j]
        p = cociente(por_t(a, a.cond1 & a.cond234, "w"), por_t(a, a.rama == j, "w"), x["RTA"], o["trimestres"]) \
            if x["RTA"][4] else 0.0
        if o["prop_cp"] == "asalariados_punto1":
            q = cociente(por_t(a, a.cond1, "w"), por_t(a, a.rama == j, "w"), x["RTA"], o["trimestres"])
        else:
            q = cociente(por_t(i, i.cond1, "w"), por_t(i, i.rama == j, "w"), x["HNA"], o["trimestres"]) \
                if x["HNA"][4] else 0.0

        base = letra_total if (o["tope_nivel"] == "letra" and j in MADRE) else x
        periodos = [4] if o["tope"] == "anual" else [0, 1, 2, 3]
        sin_tope = con_tope = v_cp = 0.0
        for t in periodos:
            if not base["HNA"][t]:
                continue
            s = base["RTA"][t] / base["HA"][t] * base["HNA"][t]
            c = min(s, base["IMB"][t])
            if base is not x:                          # tope por letra: se baja por horas
                s, c = s * parte["HNA"], c * parte["HNA"]
            sin_tope += s / len(periodos)
            con_tope += c / len(periodos)
            v_cp += (c * q if o["orden_tope"] == "antes" else min(s * q, x["IMB"][t])) / len(periodos)
        salida[j] = {
            "rta": x["RTA"][4], "imb": x["IMB"][4], "horas_asalariadas": x["HA"][4],
            "horas_no_asalariadas": x["HNA"][4], "parte_produccion_asalariados": p,
            "parte_produccion_cuentapropistas": q, "casos_eph": len(a) + len(i),
            "casos_eph_asalariados": len(a), "casos_eph_no_asalariados": len(i),
            "salario_equivalente_sin_tope": sin_tope, "salario_equivalente_con_tope": con_tope,
            "tope_activo": bool(con_tope < sin_tope), "v_asalariados": x["RTA"][4] * p, "v_cuentapropistas": v_cp}
        if j in MADRE:
            salida[j]["parte_en_la_letra"] = parte
    va = sum(r["v_asalariados"] for r in salida.values())
    vc = sum(r["v_cuentapropistas"] for r in salida.values())
    return va + vc, va, vc, salida


# ------------------------------------------------ 5. elecciones y sensibilidad
# (tema, elección, motivo, {alternativa: cambios respecto de BASE})
ELECCIONES = [
    ("Parte de producción de los cuentapropistas",
     "La propia de los no asalariados de la rama (condición 1 de D2b), ponderada por horas",
     "El salario equivalente se paga por hora: la parte que corresponde es la de las horas. La ficha admite otra lectura.",
     {"parte de los asalariados con el punto 1, por masa salarial": dict(prop_cp="asalariados_punto1"),
      "propia, ponderada por ingreso": dict(prop_cp="ingreso_propio")}),
    ("Quiénes son los cuentapropistas en la EPH",
     "CAT_OCUP 1, 2 y 4 (patrones, cuenta propia y familiares sin pago)",
     "Es el universo de las horas no asalariadas y del ingreso mixto de la CGI, a las que se aplica la parte.",
     {"solo cuenta propia (CAT_OCUP 2)": dict(cat_cp=("2",)),
      "patrones y cuenta propia": dict(cat_cp=("1", "2"))}),
    ("Ponderador de la parte de producción de los asalariados",
     "Masa salarial: P21 x PONDIIO de la ocupación principal, solo con ingreso positivo",
     "Se reparte una remuneración, no personas; PONDIIO es el ponderador del INDEC para P21 (corrige la no respuesta).",
     {"personas (PONDERA)": dict(peso_asal="personas"), "horas": dict(peso_asal="horas"),
      "masa llevada a costo laboral bruto en los registrados": dict(peso_asal="masa_bruta")}),
    ("Combinación de trimestres",
     "Cociente por trimestre, ponderado por la RTA (o las horas) trimestral de la CGI",
     "Con la inflación de 2023 no conviene sumar pesos de trimestres distintos sin un peso explícito.",
     {"acumular las cuatro muestras": dict(trimestres="acumulado")}),
    ("Período del tope", "Anual, con la columna Total de la CGI",
     "La ficha PC fija 2023 anual como período; el tope es por rama, no por trimestre.",
     {"tope trimestre por trimestre": dict(tope="trimestral")}),
    ("Orden entre el tope y la parte de producción", "Primero el tope, después la parte de producción",
     "D1b: el tope es por rama y la proporción se aplica «dentro del salario equivalente».",
     {"primero la parte, después el tope": dict(orden_tope="despues")}),
    ("Separación de software (K) y reparación (G)",
     "RTA por masa salarial, horas por horas e IMB por ingreso de los no asalariados de la EPH dentro de la letra",
     "La CGI no abre K ni G. El COU solo da el VAB de la apertura, no cuánto es remuneración.",
     {"COU: parte de la apertura en el VAB de la letra, sin vivienda propia": dict(apertura="cou"),
      "sin reparación de efectos personales": dict(sin_G_rep=True)}),
    ("Nivel del tope en software y reparación", "En la apertura", "D1a aplica el tope por rama y la rama productiva es la apertura.",
     {"en la letra entera, y se baja por horas": dict(tope_nivel="letra")}),
    ("Alcance de software", "División 72 de la CIIU 3: CAES 62, 63 y 9501",
     "Es la apertura «Informática y actividades conexas» del COU.",
     {"solo programación y consultoría (CAES 62)": dict(clases={"6300": "K", "9501": "K", "63": "K"}),
      "servicios de información (63) a O": dict(clases={"6300": "O", "63": "O"})}),
    ("Alcance de la reparación de efectos personales", "CAES 9502, 9503 y 95 sin detalle; vehículos (45) queda en comercio",
     "Equivale al grupo 526; D2 deja vehículos en comercio.",
     {"solo 9503": dict(clases={"9502": "G", "95": "G"}), "con reparación de computadoras (9501)": dict(clases={"9501": "G_rep"})}),
    ("Actividades de frontera entre letras",
     "Jardinería a A; radio y TV a O; edición a D; reparación de maquinaria a D; cloacas y residuos a O; agencias de viaje a I; veterinaria a N",
     "Correspondencia CIIU Rev. 4 (base de CAES) a CIIU Rev. 3 (letras de la CGI).",
     {"jardinería a K": dict(clases={"8102": "K"}), "radio y TV a I": dict(clases={"6000": "I", "60": "I"}),
      "residuos a D": dict(clases={"3800": "D"})}),
    ("Enseñanza y salud privadas en la EPH", "Todo lo no estatal (PP04A distinto de 1)",
     "La CGI separa público y privado; las obras sociales y fundaciones no son públicas.",
     {"solo PP04A = 2": dict(otro_tipo_privado=False)}),
    ("Empleo estatal en la rama O", "Se deja en la muestra de O",
     "D2 toma la rama O entera. La CGI define sector público como L, M y N públicas.",
     {"sin estatales en O": dict(estatal_en_O=False)}),
]


def redondear(x):
    if isinstance(x, dict):
        return {k: redondear(v) for k, v in x.items()}
    return round(x, 6 if abs(x) < 5 else 1) if isinstance(x, float) else x


def main():
    carpeta = Path(sys.argv[1])
    destino = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).resolve().parent / "resultado.json"
    cgi, cou, d = leer_cgi(carpeta), leer_cou(carpeta), leer_eph(carpeta)
    for letra in ("K", "G"):                          # el COU y la CGI deben hablar de la misma letra
        assert abs(cou[f"{letra}_total"] / cgi["VAB"][letra][4] - 1) < 0.05, (letra, cou, cgi["VAB"][letra][4])
    v, va, vc, ramas = calcular(cgi, cou, d)
    assert all(r["casos_eph_asalariados"] and r["casos_eph_no_asalariados"] for r in ramas.values())
    elecciones = []
    for tema, eleccion, motivo, alternativas in ELECCIONES:
        sens = {n: round((calcular(cgi, cou, d, **c)[0] / v - 1) * 100, 2) for n, c in alternativas.items()}
        elecciones.append({"tema": tema, "eleccion": eleccion, "motivo": motivo, "sensibilidad_pct_v": sens})
    destino.write_text(json.dumps({
        "v_total": round(v, 1), "v_asalariados": round(va, 1), "v_cuentapropistas": round(vc, 1),
        "unidad": "millones_ars", "periodo": "2023 anual", "por_rama": redondear(ramas), "elecciones": elecciones},
        ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"v = {v:,.0f}  asalariados = {va:,.0f}  cuentapropistas = {vc:,.0f}  (millones de pesos)")


if __name__ == "__main__":
    main()
