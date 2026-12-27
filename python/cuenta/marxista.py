"""Motor de c, v y s para 2023 anual (Hito B). **Revisión manual obligatoria** (AGENTS.md).

SIN VALIDAR por una persona: la app muestra c, v, s y s/v solo como experimentales (ficha PUB, python/cuenta/publicacion.py). Chequeos informa si los
controles pasan (python/cuenta/chequeos.py).

La plusvalía se calcula dos veces:
  1. por la producción:   valor agregado marxista − v, con el cuadro de oferta y utilización (COU);
  2. por la distribución: suma de los siete renglones (ficha D5b), con la cuenta de generación del ingreso (CGI).
Si no coinciden, `Bloqueado` y no hay resultado. Las dos comparten v, los impuestos, los pagos a finanzas y alquileres y la
depreciación: un error en esos cuatro datos no lo detectan (`COMPARTIDOS`).

El criterio sale de spec/cuenta_marxista_2023.yaml. Una celda vacía o una fila que falta es un error, nunca 0.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from functools import lru_cache
from math import fsum, isfinite

import yaml

from .fuentes import RAIZ, FuenteError, sha256

CONTRATO = RAIZ / "spec" / "cuenta_marxista_2023.yaml"
CONGELADO = RAIZ / "data" / "congelado"
MILLONES = 1e6
COMPARTIDOS = ("v", "impuestos_productos", "finanzas_y_alquileres", "depreciacion")


class Bloqueado(RuntimeError):
    """Un control de la cuenta no pasó: no se entrega ningún valor."""


@dataclass(frozen=True)
class Control:
    id: str
    diferencia: float          # en la unidad de la tolerancia
    tolerancia: float
    tipo: str                  # millones | pct
    detalle: str = ""

    @property
    def ok(self) -> bool:
        return isfinite(self.diferencia) and abs(self.diferencia) <= self.tolerancia


@dataclass(frozen=True)
class CuentaMarxista:
    c: float
    v: float
    s: float
    v_ramas: dict[str, dict[str, float]]
    renglones: dict[str, float]
    valor_total: float
    controles: list[Control]


def cargar() -> dict:
    return yaml.safe_load(CONTRATO.read_text(encoding="utf-8"))


def _manifiesto() -> dict:
    return json.loads((CONGELADO / "manifest.json").read_text(encoding="utf-8"))["fuentes"]


def _ruta(clave: str):
    f = _manifiesto()[clave]
    ruta = CONGELADO / f["archivo"]
    if sha256(ruta) != f["sha256"]:
        raise FuenteError(f"{f['archivo']} no coincide con el manifiesto")
    return ruta


@lru_cache(maxsize=None)
def _libro(clave: str):
    import xlrd
    return xlrd.open_workbook(str(_ruta(clave)))


def _celda(hoja, r: int, j: int, marca_cero: str | None = None) -> float:
    x = hoja.cell_value(r, j)
    if marca_cero and str(x).strip() == marca_cero:
        return 0.0                                     # «///»: no corresponde, cero estructural (ficha NC)
    if not isinstance(x, float) or not isfinite(x):
        raise FuenteError(f"{hoja.name}: celda ({r}, {j}) sin número: {x!r}")
    return x


def _codigo(x) -> str:
    t = str(x).strip()
    return t[:-2] if t.endswith(".0") else t


def _columna_anual(hoja, anio: int, f_anio: int, f_trim: int) -> int:
    actual = None
    for j in range(2, hoja.ncols):
        a = str(hoja.cell_value(f_anio, j)).strip()
        if a:
            actual = int(a[:4])
        if actual == anio and str(hoja.cell_value(f_trim, j)).strip() == "Total":
            return j
    raise FuenteError(f"{hoja.name}: sin columna anual {anio}")


class Cgi:
    """Valores anuales por letra. En M y N se usan las aperturas pública y privada (ficha MN2)."""

    def __init__(self, contrato: dict):
        self.corr = json.loads((CONGELADO / "correspondencia_serie_cgi.json").read_text(encoding="utf-8"))
        self.libro, self.anio = _libro(contrato["fuentes"]["cgi"]), contrato["periodo"]

    @lru_cache(maxsize=None)
    def __call__(self, variable: str, letra: str) -> float:
        hoja = self.libro.sheet_by_name(self.corr["hojas"][variable])
        j = _columna_anual(hoja, self.anio, self.corr["fila_encabezado_anio"], self.corr["fila_encabezado_trimestre"])
        regla = self.corr["ramas"].get(letra) or self.corr["aperturas"][letra]
        col, texto = (0, regla["codigo"]) if "codigo" in regla else (1, regla["etiqueta"])
        filas = [r for r in range(hoja.nrows) if str(hoja.cell_value(r, col)).strip() == texto]
        if len(filas) != 1:
            raise FuenteError(f"{hoja.name}: {texto!r} aparece {len(filas)} veces")
        return _celda(hoja, filas[0], j, "///")


class Cou:
    def __init__(self, contrato: dict):
        self.h = _libro(contrato["fuentes"]["cou"]).sheet_by_name(f"Mat_Ut_pc_{contrato['periodo']}")
        encabezado = [_codigo(x) for x in self.h.row_values(4)]
        fin = encabezado.index("UI")
        self.col = {c: j for j, c in enumerate(encabezado[:fin]) if j >= 2}
        filas = [_codigo(self.h.cell_value(r, 1)) for r in range(self.h.nrows)]
        self.fila = {c: r for r, c in enumerate(filas) if r >= 5 and c}
        if len([f for f in filas[5:] if f]) != len(self.fila):
            raise FuenteError("COU: códigos de producto repetidos")

    def suma(self, fila: str, ramas) -> float:
        return fsum(_celda(self.h, self.fila[fila], self.col[r]) for r in ramas)


def _impuestos(contrato: dict) -> float:
    hoja = _libro(contrato["fuentes"]["oferta_demanda"]).sheet_by_name("cuadro 12")
    j = _columna_anual(hoja, contrato["periodo"], 3, 4)
    codigos = [str(hoja.cell_value(r, 0)).strip() for r in range(hoja.nrows)]
    return fsum(_celda(hoja, codigos.index(c), j) for c in contrato["impuestos_productos"])


def _desgaste(contrato: dict) -> tuple[dict[str, float], dict, dict]:
    """Depreciación de todo el país por activo, a precios corrientes (ficha D4), con las tablas de stock (cuadros 10 y 9)."""
    anio = contrato["periodo"]
    tabla = json.loads((CONGELADO / "stock_capital_cuadros_9_10.json").read_text(encoding="utf-8"))
    if tabla["fuente_sha256"] != _manifiesto()[contrato["fuentes"]["stock"]]["sha256"]:
        raise FuenteError("la tabla del stock de capital no sale del PDF congelado")
    k = {f["id"]: f["valores"] for f in tabla["cuadro_10"]["filas"]}
    c9 = {f["id"]: f for f in tabla["cuadro_9"]["filas"]}
    libro = _libro(contrato["fuentes"]["oferta_demanda"])
    const, corr = libro.sheet_by_name("cuadro 6"), libro.sheet_by_name("cuadro 14")
    j = _columna_anual(const, anio, 3, 4)
    dep = {}
    for activo, d in contrato["depreciacion"]["activos"].items():
        inv = fsum(_celda(const, r, j) for r in d["inversion"])
        inv_corr = fsum(_celda(corr, r, j) for r in d["inversion"])
        variacion = sum(k[x][str(anio)] - k[x][str(anio - 1)] for x in d["stock"])
        dep[activo] = (inv - variacion) * inv_corr / inv
    return dep, k, c9


def _precios_del_capital(contrato: dict) -> dict[str, float]:
    """Precio de cada activo en el año, con 2004 = 1: inversión corriente sobre inversión a precios de 2004."""
    libro = _libro(contrato["fuentes"]["oferta_demanda"])
    const, corr = libro.sheet_by_name("cuadro 6"), libro.sheet_by_name("cuadro 14")
    j = _columna_anual(const, contrato["periodo"], 3, 4)
    return {a: fsum(_celda(corr, r, j) for r in d["inversion"]) / fsum(_celda(const, r, j) for r in d["inversion"])
            for a, d in contrato["depreciacion"]["activos"].items()}


def _maquinaria(dep: dict, c9: dict) -> tuple[float, float]:
    """(maquinaria agropecuaria, resto de la maquinaria y transporte)."""
    agro = {o: c9["otra_maquinaria_29_agropecuaria"][o] / (c9["otra_maquinaria"][o] + c9["tic"][o]) for o in ("nacional", "importado")}
    del_agro = dep["maquinaria_nacional"] * agro["nacional"] + dep["maquinaria_importada"] * agro["importado"]
    return del_agro, dep["maquinaria_nacional"] + dep["maquinaria_importada"] + dep["transporte_nacional"] + dep["transporte_importado"] - del_agro


def _vab_con_maquinaria(contrato: dict, cou: Cou) -> float:
    """Valor agregado entre el que se reparte la maquinaria sin apertura: todo menos la vivienda propia y el agro."""
    todas = [r for x in contrato["ramas_cou"].values() for r in x]
    return cou.suma("VAB", todas) - cou.suma("VAB", ["701 A"]) - cou.suma("VAB", contrato["ramas_cou"]["A"])


def depreciacion(contrato: dict, cou: Cou, toda_la_maquinaria: bool = False) -> dict[str, float]:
    """Depreciación productiva a precios corrientes (ficha D4), por componente. `toda_la_maquinaria`: extremo del rango que pide D4."""
    anio = contrato["periodo"]
    dep, k, c9 = _desgaste(contrato)
    ramas, prod = contrato["ramas_cou"], contrato["productivas"]
    letras = [x[0] for x in prod["letras"]]                                              # M_privada → M
    sw = parte_de_letra(contrato, cou, "SW")
    edificios = (fsum(c9[f"edif_privada_{x}"]["total"] for x in letras) + sw * c9["edif_privada_K"]["total"]) / c9["edif_privada"]["total"]
    construcciones = k["viviendas"][str(anio)] + k["estructuras"][str(anio)]
    dep_agro, resto = _maquinaria(dep, c9)
    parte = (cou.suma("VAB", ramas_productivas(contrato)) - cou.suma("VAB", ramas["A"])) / _vab_con_maquinaria(contrato, cou)
    return {
        "edificios": dep["construcciones"] * k["edif_privada"][str(anio)] / construcciones * edificios,
        "infraestructura_empresas": dep["construcciones"] * k["infra_empresas"][str(anio)] / construcciones,
        "maquinaria_agropecuaria": dep_agro,
        "resto_maquinaria": resto * (1.0 if toda_la_maquinaria else parte),
    }


def ramas_productivas(contrato: dict) -> list[str]:
    p = contrato["productivas"]
    return [r for x in p["letras"] for r in contrato["ramas_cou"][x]] + [d["cou"] for d in p["partes"].values()]


def parte_de_letra(contrato: dict, cou: Cou, parte: str) -> float:
    """Peso de una rama del COU en el valor agregado de su letra (software sin contar la vivienda propia)."""
    d = contrato["productivas"]["partes"][parte]
    return cou.suma("VAB", [d["cou"]]) / cou.suma("VAB", [r for r in contrato["ramas_cou"][d["letra"]] if r not in d["sin"]])


def _personal() -> dict:
    datos = json.loads((CONGELADO / "personal_produccion_2023.json").read_text(encoding="utf-8"))
    man = _manifiesto()
    if any(man[k]["sha256"] != h for k, h in datos["fuentes_sha256"].items()):
        raise FuenteError("personal_produccion_2023.json no sale de la EPH congelada")
    return datos["ramas"]


def capital_variable(contrato: dict, cgi: Cgi, cou: Cou) -> dict[str, dict[str, float]]:
    """v por rama: asalariados de producción (D2b, D6) y salario equivalente con tope de los cuentapropistas (D1b, D4b)."""
    personal, p = _personal(), contrato["productivas"]
    ambito = {x: (x, 1.0) for x in p["letras"]} | {k: (d["letra"], parte_de_letra(contrato, cou, k)) for k, d in p["partes"].items()}
    out = {}
    for rama, (letra, peso) in ambito.items():
        rta, imb = cgi("RTA", letra) * peso, cgi("IMB", letra) * peso
        horas_a = cgi("HA_reg", letra) + cgi("HA_noreg", letra)
        if horas_a <= 0 or imb < 0:
            raise Bloqueado(f"{rama}: caso límite sin regla (ficha Q8)")
        equivalente = rta / horas_a * cgi("HNA", letra)
        con_tope = min(equivalente, imb)
        out[rama] = {"rta": rta, "imb": imb, "equivalente": equivalente, "equivalente_con_tope": con_tope,
                     "asalariados": rta * personal[rama]["asalariados_d2b"],
                     "cuentapropistas": con_tope * personal[rama]["cuentapropistas_d2"]}
    return out


def _vbp_letra(contrato: dict, letra: str) -> tuple[float, float]:
    """VBP y VAB anuales de una letra en sh_VBP_VAB (otro archivo que el COU)."""
    corr = json.loads((CONGELADO / "correspondencia_sh_vbp_vab.json").read_text(encoding="utf-8"))
    libro, anio, etiqueta = _libro(contrato["fuentes"]["produccion"]), contrato["periodo"], corr["ramas"][letra]
    h2, h4 = libro.sheet_by_name("Cuadro 2"), libro.sheet_by_name("Cuadro 4")
    j2 = [str(x).strip()[:4] for x in h2.row_values(3)].index(str(anio))

    def fila(h):
        r = [i for i in range(h.nrows) if any(str(h.cell_value(i, c)).strip() == etiqueta for c in (0, 1))]
        if len(r) != 1:
            raise FuenteError(f"{h.name}: {etiqueta!r} aparece {len(r)} veces")
        return r[0]
    return _celda(h2, fila(h2), j2), _celda(h4, fila(h4), _columna_anual(h4, anio, 3, 4))


def por_la_produccion(contrato: dict, cou: Cou, v: float, fin: float, imp: float, dep: float) -> float:
    return (cou.suma("VAB", ramas_productivas(contrato)) + cou.suma("VBP", contrato["comercio"]) + fin + imp - dep) - v


def por_la_distribucion(contrato: dict, cgi: Cgi, cou: Cou, ramas: dict, fin: float, imp: float, dep: float) -> dict[str, float]:
    p = contrato["productivas"]
    rep, sw = parte_de_letra(contrato, cou, "G_rep"), parte_de_letra(contrato, cou, "SW")
    prod = {x: fsum(cgi(x, y) for y in p["letras"]) for x in ("RTA", "IMB", "OINS", "EBE")}
    for x in prod:
        prod[x] += cgi(x, "G") * rep
    de_sw = {x: cgi(x, "K") * sw for x in ("RTA", "IMB", "OINS")}
    for x, y in de_sw.items():
        prod[x] += y
    prod["EBE"] += cou.suma("VAB", [p["partes"]["SW"]["cou"]]) - fsum(de_sw.values())     # K incluye vivienda propia: no se reparte su EBE
    com = {x: cgi(x, "G") * (1 - rep) for x in ("RTA", "IMB", "OINS", "EBE")}
    vbp_g, vab_g = _vbp_letra(contrato, "G")
    va = fsum(r["asalariados"] for r in ramas.values())
    vc = fsum(r["cuentapropistas"] for r in ramas.values())
    return {
        "excedente_empresas": prod["EBE"] + com["EBE"] - dep,
        "impuestos_netos": imp + prod["OINS"] + com["OINS"],
        "salarios_improductivos": prod["RTA"] - va + com["RTA"],
        "insumos_comercio": vbp_g - vab_g - cou.suma("Total", [p["partes"]["G_rep"]["cou"]]),
        "cuentapropistas_comercio": com["IMB"],
        "finanzas_y_alquileres": fin,
        "cuentapropistas_productivas": prod["IMB"] - vc,
    }


def evaluar(contrato: dict | None = None) -> CuentaMarxista:
    """Calcula y controla. Si un control no pasa, `Bloqueado`: no se entrega ningún valor."""
    k = contrato or cargar()
    cgi, cou, tol = Cgi(k), Cou(k), k["controles"]
    controles: list[Control] = []

    def control(id_: str, diferencia: float, detalle: str = "") -> None:
        controles.append(Control(id_, diferencia, float(tol[id_]["tolerancia"]), tol[id_]["tipo"], detalle))

    listadas = [r for x in k["ramas_cou"].values() for r in x]
    if sorted(listadas) != sorted(cou.col):
        raise Bloqueado("el contrato no cubre cada rama del COU una sola vez")
    por_letra = {x: cou.suma("VAB", r) - cgi("VAB", x) for x, r in k["ramas_cou"].items()}
    peor = max(por_letra, key=lambda x: abs(por_letra[x]))
    control("ramas_cou_cgi", por_letra[peor], peor)
    control("produccion_cou", cou.suma("VBP", listadas) - cou.suma("Total", listadas) - cou.suma("VAB", listadas))

    ramas = capital_variable(k, cgi, cou)
    control("tope_cuentapropistas", max(0.0, max(r["equivalente_con_tope"] - r["imb"] for r in ramas.values())))
    v = fsum(r["asalariados"] + r["cuentapropistas"] for r in ramas.values())
    fin = fsum(cou.suma(x, ramas_productivas(k)) for x in k["finanzas_y_alquileres"])
    imp, dep = _impuestos(k), fsum(depreciacion(k, cou).values())

    s = por_la_produccion(k, cou, v, fin, imp, dep)
    renglones = por_la_distribucion(k, cgi, cou, ramas, fin, imp, dep)
    if list(renglones) != k["renglones"]:
        raise Bloqueado("los renglones no son los de la ficha D5b")
    control("dos_formulas", s - fsum(renglones.values()))

    productivas = ramas_productivas(k)
    c = cou.suma("Total", productivas) - fin + dep
    total = cou.suma("VBP", productivas) + cou.suma("VBP", k["comercio"]) + imp
    control("valor_total", c + v + s - total)

    malos = [x.id for x in controles if not x.ok]
    if malos:
        raise Bloqueado(f"controles que no pasan: {', '.join(malos)}")
    return CuentaMarxista(c, v, s, ramas, renglones, total, controles)



def excedente_por_rama(cuenta: CuentaMarxista, contrato: dict | None = None) -> list[dict]:
    """Ficha DR: valor agregado menos v en cada rama, con (mínimo, máximo) de excedente y de excedente por peso de v.

    Es lo que la rama se queda, no la plusvalía que produce. El agro va siempre como rango.
    """
    k = contrato or cargar()
    cou, personal, regla = Cou(k), _personal(), k["excedente_por_rama"]
    partes = k["productivas"]["partes"]
    vab = {r: cou.suma("VAB", [partes[r]["cou"]] if r in partes else k["ramas_cou"][r]) for r in cuenta.v_ramas}
    v = {r: x["asalariados"] + x["cuentapropistas"] for r, x in cuenta.v_ramas.items()}
    chicas = [r for r in v if personal[r]["casos"] < regla["casos_minimos"]]

    filas = []
    for r in v:
        if r in chicas:
            continue
        vs = [v[r]]
        if r == "A":
            x, distancia = cuenta.v_ramas[r], personal[r]["cuentapropistas_d2"] - personal[r]["asalariados_d2b"]
            vs = [x["rta"] * p + x["equivalente_con_tope"] * min(1.0, p + distancia) for p in regla["agro_proporcion_produccion"]]
        exc = [vab[r] - y for y in vs]
        filas.append({"id": r, "excedente": (min(exc), max(exc)), "por_peso_de_v": (min(e / y for e, y in zip(exc, vs)), max(e / y for e, y in zip(exc, vs)))})
    e, y = fsum(vab[r] - v[r] for r in chicas), fsum(v[r] for r in chicas)
    filas.sort(key=lambda f: -sum(f["por_peso_de_v"]))
    return filas + [{"id": "otras", "excedente": (e, e), "por_peso_de_v": (e / y, e / y)}]


def desgaste_industria(contrato: dict, cou: Cou) -> float:
    """Capital fijo consumido por la industria, con el criterio de `depreciacion`: edificios por su apertura y maquinaria según el valor agregado."""
    anio = str(contrato["periodo"])
    dep, k, c9 = _desgaste(contrato)
    edificios = dep["construcciones"] * k["edif_privada"][anio] / (k["viviendas"][anio] + k["estructuras"][anio])
    vab = cou.suma("VAB", contrato["ramas_cou"]["D"])
    return edificios * c9["edif_privada_D"]["total"] / c9["edif_privada"]["total"] + _maquinaria(dep, c9)[1] * vab / _vab_con_maquinaria(contrato, cou)


def otros_metodos(cuenta: CuentaMarxista, contrato: dict | None = None) -> dict[str, dict[str, tuple[float, float]]]:
    """Ficha MT: (v, s) del país y de la industria según tres métodos. Un ámbito que el método no cubre no aparece.

    En la industria, los tres restan el mismo desgaste. Es lo que la rama se queda, no la plusvalía que produce (ficha DR).
    """
    k = contrato or cargar()
    cgi, cou = Cgi(k), Cou(k)
    vab, rta, oins = cgi("VAB", "D"), cgi("RTA", "D"), cgi("OINS", "D")
    neto = vab - desgaste_industria(k, cou)
    v_ind = cuenta.v_ramas["D"]["asalariados"] + cuenta.v_ramas["D"]["cuentapropistas"]
    por_puesto = rta / (cgi("PA_reg", "D") + cgi("PA_noreg", "D"))
    v_todos = rta + por_puesto * cgi("PNA", "D")              # un salario medio por cada puesto no asalariado
    salarios = fsum(cgi("RTA", x) for x in k["ramas_cou"])
    excedente = fsum(cgi(h, x) for h in ("EBE", "IMB") for x in k["ramas_cou"])
    return {
        "shaikh_tonak": {"pais": (cuenta.v, cuenta.s), "industria": (v_ind, neto - v_ind)},
        "maito": {"pais": (salarios, excedente - fsum(_desgaste(k)[0].values())), "industria": (rta, neto - oins - rta)},
        "inigo_carrera": {"industria": (v_todos, neto - v_todos)},
    }


def _capital_industria_2004(contrato: dict) -> float:
    """Stock neto de la industria en millones de pesos de 2004: el último de la serie, llevado al año con la capacidad (producción / uso)."""
    d = json.loads((CONGELADO / "capital_industria.json").read_text(encoding="utf-8"))
    if d["fuente_sha256"] != _manifiesto()[contrato["fuentes"]["capital_industria"]]["sha256"]:
        raise FuenteError("capital_industria.json no sale de la planilla congelada")
    base, anio = str(contrato["ganancia_industria"]["ultimo_dato"]), str(contrato["periodo"])
    corr = json.loads((CONGELADO / "correspondencia_sh_vbp_vab.json").read_text(encoding="utf-8"))
    h = _libro(contrato["fuentes"]["produccion"]).sheet_by_name("Cuadro 1")                  # VBP a precios de 2004
    encabezado = [str(x).strip()[:4] for x in h.row_values(3)]
    filas = [i for i in range(h.nrows) if any(str(h.cell_value(i, c)).strip() == corr["ramas"]["D"] for c in (0, 1))]
    if len(filas) != 1:
        raise FuenteError("Cuadro 1: la industria no aparece una sola vez")
    produccion = {a: _celda(h, filas[0], encabezado.index(a)) for a in (base, anio)}
    uso = {}
    for a in (base, anio):
        meses = d["uso_capacidad_pct"][a]["valores"]
        if len(meses) != 12:
            raise FuenteError(f"uso de la capacidad: {a} no tiene doce meses")
        uso[a] = fsum(meses) / 12
    return d["stock_neto_millones_de_pesos_de_2004"][base] * (produccion[anio] / produccion[base]) / (uso[anio] / uso[base])


def ganancia_industria(cuenta: CuentaMarxista, contrato: dict | None = None) -> dict:
    """Ficha TG: tasa de ganancia de la industria sobre el capital adelantado, como rango según los precios del capital fijo.

    La ganancia es la del método de Iñigo Carrera (ficha MT). Millones de pesos del año; tasas en %.
    """
    k = contrato or cargar()
    cou, precio = Cou(k), _precios_del_capital(k)
    stock = _desgaste(k)[1]
    a0, a1 = str(k["periodo"] - 1), str(k["periodo"])
    volumen = {x: (stock[x][a0] + stock[x][a1]) / 2 for x in k["ganancia_industria"]["capital_de_empresas"]}
    activo = {x: a for a, d in k["depreciacion"]["activos"].items() for x in d["stock"]}
    valor = {x: q * precio[activo.get(x, "construcciones")] for x, q in volumen.items()}     # edificios e infraestructura: construcciones
    equipos = [x for x in volumen if x in activo]
    precios = {
        "equipos": fsum(valor[x] for x in equipos) / fsum(volumen[x] for x in equipos),
        "medio": fsum(valor.values()) / fsum(volumen.values()),
        "construcciones": precio["construcciones"],
    }
    v, s = otros_metodos(cuenta, k)["inigo_carrera"]["industria"]
    circulante = (cou.suma("Total", k["ramas_cou"]["D"]) + v) / k["ganancia_industria"]["rotacion"]
    fijo = {x: _capital_industria_2004(k) * p for x, p in precios.items()}
    return {"ganancia": s, "capital_circulante": circulante, "capital_fijo": fijo,
            "tasa_pct": {x: 100 * s / (y + circulante) for x, y in fijo.items()}}


def sensibilidades(cuenta: CuentaMarxista, contrato: dict | None = None) -> dict[str, tuple[float, float]]:
    """(v, s) si cambia una sola decisión. Son las variantes que las fichas piden dejar a la vista; no reemplazan a la base."""
    k = contrato or cargar()
    cgi, cou, personal = Cgi(k), Cou(k), _personal()
    ramas, valor_agregado = cuenta.v_ramas, cuenta.v + cuenta.s

    # LV, duda 2: solo las horas de quienes trabajan por su cuenta, sin patrones ni familiares sin sueldo.
    sin_patrones = fsum(x["asalariados"] + min(x["equivalente"] * personal[r]["horas_cuenta_propia"], x["imb"]) * personal[r]["cuentapropistas_d2"]
                        for r, x in ramas.items())
    # D1b, opción B: el ingreso mixto de las ramas productivas no es v ni s.
    solo_asalariados = fsum(x["asalariados"] for x in ramas.values())
    imb = fsum(x["imb"] for x in ramas.values())
    # D2, punto 2: enseñanza y salud públicas como productivas.
    publicas = ("M_publica", "N_publica")
    cou_pub = [r for x in publicas for r in k["ramas_cou"][x]]
    v_pub = cuenta.v + fsum(cgi("RTA", x) * personal[x]["asalariados_d2b"] for x in publicas)
    va_pub = valor_agregado + cou.suma("VAB", cou_pub) + fsum(cou.suma(x, cou_pub) for x in k["finanzas_y_alquileres"])
    # D4, punto 3: toda la maquinaria sin apertura, a las ramas productivas.
    dep_extra = fsum(depreciacion(k, cou, True).values()) - fsum(depreciacion(k, cou).values())
    return {
        "sin_patrones": (sin_patrones, valor_agregado - sin_patrones),
        "cuentapropistas_aparte": (solo_asalariados, valor_agregado - solo_asalariados - imb),
        "publicas": (v_pub, va_pub - v_pub),
        "maquinaria": (cuenta.v, cuenta.s - dep_extra),
    }
