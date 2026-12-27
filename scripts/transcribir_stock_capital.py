"""Transcribe los cuadros 9 y 10 del stock de capital del INDEC (PDF congelado) a una tabla JSON.

No calcula nada: copia los valores publicados. Si el PDF no tiene exactamente las filas esperadas, se detiene.
Requiere `pdftotext` (poppler). El motor lee el JSON; no necesita el PDF ni poppler.

Uso:
    python3 scripts/transcribir_stock_capital.py             # compara el PDF con el JSON guardado
    python3 scripts/transcribir_stock_capital.py --escribir  # genera el JSON
"""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

DIR = Path(__file__).resolve().parent.parent / "data" / "congelado"
PDF = DIR / "productividad_stock_capital_10_26.pdf"
SALIDA = DIR / "stock_capital_cuadros_9_10.json"
NUMERO = re.compile(r"(?<![\d.])\d{1,3}(?:\.\d{3})+(?![\d.])")

# Cuadro 9, en el orden del PDF: (id, código, CIIU, etiqueta, palabra que tiene que estar en el renglón del PDF).
# La palabra es None si el PDF parte la etiqueta en dos renglones.
CUADRO_9 = [
    ("total", "AN11", None, "Stock de capital", "Stock de capital"),
    ("viviendas", "AN111", None, "Viviendas", "Viviendas"),
    ("viviendas_casas", None, None, "Casas", "Casas"),
    ("viviendas_departamentos", None, None, "Departamentos", "Departamentos"),
    ("viviendas_deficitarias", None, None, "Deficitarias", "Deficitarias"),
    ("estructuras", "AN112", None, "Otros edificios y estructuras", "Otros edificios"),
    ("edif_privada", "AN1121_S11", None, "Edificación no residencial privada", "no residencial privada"),
    ("edif_privada_A", None, "A", "Agricultura, ganadería, caza y silvicultura", "Agricultura"),
    ("edif_privada_B", None, "B", "Pesca", "Pesca"),
    ("edif_privada_C", None, "C", "Explotación de minas y canteras", "minas y canteras"),
    ("edif_privada_D", None, "D", "Industria manufacturera", "Industria manufacturera"),
    ("edif_privada_E", None, "E", "Electricidad, gas y agua", "Electricidad, gas"),
    ("edif_privada_F", None, "F", "Construcción", "Construcción"),
    ("edif_privada_G", None, "G", "Comercio mayorista, minorista y reparaciones", "Comercio"),
    ("edif_privada_H", None, "H", "Hoteles y restaurantes", "Hoteles"),
    ("edif_privada_I", None, "I", "Transporte, almacenamiento y comunicaciones", "Transporte, almacenamiento"),
    ("edif_privada_J", None, "J", "Intermediación financiera", "Intermediación financiera"),
    ("edif_privada_K", None, "K", "Actividades inmobiliarias, empresariales y de alquiler", "inmobiliarias"),
    ("edif_privada_M", None, "M", "Enseñanza", "Enseñanza"),
    ("edif_privada_N", None, "N", "Servicios sociales y de salud", "Servicios sociales"),
    ("edif_privada_O", None, "O", "Otras actividades de servicios comunitarias, sociales y personales", None),
    ("infra_empresas", "AN1122_S11", None, "Infraestructura empresas", "Infraestructura empresas"),
    ("infra_empresas_pozos", None, None, "Pozos hidrocarburos", "Pozos"),
    ("infra_empresas_mineria", None, None, "Minería", "Minería"),
    ("infra_empresas_electricidad", None, None, "Electricidad", "Electricidad"),
    ("infra_empresas_ductos", None, None, "Ductos", "Ductos"),
    ("infra_empresas_agua", None, None, "Agua y saneamiento", "Agua y saneamiento"),
    ("infra_empresas_ferrocarriles", None, None, "Ferrocarriles y subtes", "Ferrocarriles"),
    ("infra_empresas_automotor", None, None, "Infraestructura de transporte automotor", "transporte automotor"),
    ("infra_empresas_puertos", None, None, "Puertos", "Puertos"),
    ("infra_empresas_aeropuertos", None, None, "Aeropuertos", "Aeropuertos"),
    ("infra_empresas_tic", None, None, "TIC", "TIC"),
    ("infra_gobierno", "AN1121_AN1122_S13", None, "Infraestructura de gobierno general", "gobierno general"),
    ("infra_gobierno_vial", None, None, "Infraestructura vial", "vial"),
    ("infra_gobierno_urbana", None, None, "Infraestructura y equipamiento urbano", "urbano"),
    ("infra_gobierno_educacion", None, None, "Educación pública", "Educación pública"),
    ("infra_gobierno_salud", None, None, "Salud pública", "Salud pública"),
    ("infra_gobierno_administracion", None, None, "Edificación administración pública y otros", "administración pública"),
    ("maquinaria", "AN113", None, "Maquinaria y equipo", "Maquinaria y equipo"),
    ("transporte", "AN1131", None, "Equipo de transporte", "Equipo de transporte"),
    ("transporte_34", None, "34", "Vehículos automotores, remolques y semirremolques", "Vehículos"),
    ("transporte_35", None, "35", "Otros tipos de equipo de transporte", "Otros tipos"),
    ("tic", "AN1132", None, "Equipo TIC", "Equipo TIC"),
    ("tic_30", None, "30", "Maquinaria de oficina, contabilidad e informática", "oficina"),
    ("tic_32", None, "32", "Equipo y aparatos de radio, televisión y comunicaciones", None),
    ("otra_maquinaria", "AN1139", None, "Otra maquinaria y equipo", "Otra maquinaria"),
    ("otra_maquinaria_28", None, "28", "Productos elaborados de metal, excepto maquinaria y equipo", None),
    ("otra_maquinaria_29", None, "29", "Maquinaria y equipo n.c.p.", "Maquinaria y equipo n.c.p."),
    ("otra_maquinaria_29_agropecuaria", None, "29211/12/13", "Maquinaria agropecuaria y forestal", "agropecuaria"),
    ("otra_maquinaria_31", None, "31", "Maquinaria y aparatos eléctricos n.c.p.", "eléctricos"),
    ("otra_maquinaria_33", None, "33", "Instrumentos médicos, ópticos y de precisión y relojes", "Instrumentos"),
    ("otra_maquinaria_36", None, "36", "Muebles; Industrias manufactureras n.c.p.", "Muebles"),
]

# Cuadro 10, en el orden del PDF (se repite en cada bloque de años).
CUADRO_10 = [
    ("total", "AN11", "Stock de capital"),
    ("viviendas", "AN111", "Viviendas"),
    ("estructuras", "AN112", "Otros edificios y estructuras"),
    ("edif_privada", "AN1121_S11", "Edificación no residencial privada"),
    ("infra_empresas", "AN1122_S11", "Infraestructura empresas"),
    ("infra_gobierno", "AN1121_AN1122_S13", "Infraestructura de gobierno general"),
    ("maquinaria", "AN113", "Maquinaria y equipo"),
    ("maquinaria_nacional", "AN113_S1", "Maquinaria y equipo nacional"),
    ("transporte_nacional", "AN1131_S1", "Equipo de transporte nacional"),
    ("otra_nacional", "AN1132_AN1139_S1", "Otra maquinaria y equipo nacional"),
    ("maquinaria_importada", "AN113_S2", "Maquinaria y equipo importado"),
    ("transporte_importado", "AN1131_S2", "Equipo de transporte importado"),
    ("otra_importada", "AN1132_AN1139_S2", "Otra maquinaria y equipo importado"),
]


def _pagina(n: int) -> list[str]:
    r = subprocess.run(["pdftotext", "-f", str(n), "-l", str(n), "-layout", str(PDF), "-"],
                       check=True, capture_output=True, text=True)
    return r.stdout.splitlines()


def _exigir(condicion: bool, mensaje: str) -> None:
    if not condicion:
        raise SystemExit(f"ERROR: {mensaje}. No se escribe nada.")


def _numeros(linea: str) -> list[int]:
    return [int(x.replace(".", "")) for x in NUMERO.findall(linea)]


def cuadro_9() -> list[dict]:
    lineas = _pagina(53)
    _exigir(any("Cuadro 9." in x and "precios corrientes. Año 2024" in x for x in lineas), "la página 53 no es el cuadro 9")
    filas = [(x, n) for x in lineas if (n := _numeros(x))]
    _exigir(len(filas) == len(CUADRO_9), f"cuadro 9: {len(filas)} filas, se esperaban {len(CUADRO_9)}")
    salida = []
    for (linea, n), (id_, codigo, ciiu, etiqueta, palabra) in zip(filas, CUADRO_9):
        _exigir(palabra is None or palabra in linea, f"cuadro 9: se esperaba {etiqueta!r} en {linea.strip()!r}")
        _exigir(len(n) in (1, 3), f"cuadro 9: {len(n)} valores en {etiqueta!r}")
        metodo = re.search(r"\b(VH|PIM)\s*$", linea)
        salida.append({"id": id_, "codigo": codigo, "ciiu": ciiu, "etiqueta": etiqueta,
                       "nacional": n[0] if len(n) == 3 else None, "importado": n[1] if len(n) == 3 else None,
                       "total": n[-1], "metodo": metodo.group(1) if metodo else None})
    return salida


def cuadro_10() -> list[dict]:
    lineas = _pagina(54) + _pagina(55)
    _exigir(any("Cuadro 10." in x and "a precios de 2004. Años 2004-2025" in x for x in lineas), "la página 54 no es el cuadro 10")
    series: dict[str, dict[str, int]] = {id_: {} for id_, _, _ in CUADRO_10}
    anios: list[str] = []
    fila = len(CUADRO_10)
    for x in lineas:
        if "Tipo de activo" in x:
            _exigir(fila == len(CUADRO_10), "cuadro 10: bloque incompleto")
            anios, fila = re.findall(r"\b20\d\d\b", x), 0
        elif anios and (n := _numeros(x)):
            _exigir(fila < len(CUADRO_10) and len(n) == len(anios), f"cuadro 10: renglón inesperado {x.strip()!r}")
            id_, codigo, _ = CUADRO_10[fila]
            _exigir(x.split()[0] == codigo or id_ == "infra_gobierno", f"cuadro 10: se esperaba {codigo} en {x.strip()!r}")
            series[id_].update(zip(anios, n))
            fila += 1
    _exigir(fila == len(CUADRO_10), "cuadro 10: último bloque incompleto")
    esperados = [str(a) for a in range(2004, 2026)]
    _exigir(all(list(v) == esperados for v in series.values()), "cuadro 10: faltan años")
    return [{"id": id_, "codigo": c, "etiqueta": e, "valores": series[id_]} for id_, c, e in CUADRO_10]


def transcribir() -> dict:
    return {
        "nota": "Transcripción de los valores publicados; la genera scripts/transcribir_stock_capital.py. No editar a mano. null = el cuadro no lo publica.",
        "fuente": PDF.name,
        "fuente_sha256": hashlib.sha256(PDF.read_bytes()).hexdigest(),
        "estado_datos": {"2024": "provisorios", "2025": "preliminares"},
        "cuadro_9": {"titulo": "Stock de capital. Año 2024", "pagina": 53, "unidad": "millones_ars", "precios": "corrientes",
                     "anio": 2024, "filas": cuadro_9()},
        "cuadro_10": {"titulo": "Stock de capital. Años 2004-2025", "paginas": [54, 55], "unidad": "millones_ars",
                      "precios": "constantes_2004", "filas": cuadro_10()},
    }


def main() -> int:
    texto = json.dumps(transcribir(), ensure_ascii=False, indent=1) + "\n"
    if "--escribir" in sys.argv[1:]:
        SALIDA.write_text(texto, encoding="utf-8")
        print(f"escrito {SALIDA.name}")
        return 0
    igual = SALIDA.exists() and SALIDA.read_text(encoding="utf-8") == texto
    print("OK: la tabla coincide con el PDF" if igual else "ERROR: la tabla no coincide con el PDF")
    return 0 if igual else 1


if __name__ == "__main__":
    sys.exit(main())
