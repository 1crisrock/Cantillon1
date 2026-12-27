"""C4 — Congela las fuentes de la cuenta de referencia 2024-T1.

Es la única pieza del Hito A que toca la red (regla 14). El motor solo lee
`data/congelado/` y verifica cada SHA-256 contra `data/congelado/manifest.json`.

Uso:
    python3 scripts/congelar_fuentes.py            # verifica los archivos congelados (sin red)
    python3 scripts/congelar_fuentes.py --congelar # descarga lo que falte y escribe el manifiesto
    python3 scripts/congelar_fuentes.py --live     # compara con la versión vigente; nunca cambia nada

Reglas:
- Un archivo ya congelado nunca se reemplaza. Si la fuente cambió, `--live` lo avisa
  y hace falta una ficha nueva (ver decisiones/Q3 y decisiones/VBP).
- Las fichas aprobadas fijan el SHA-256 esperado del CSV 323.1 y del xls; si la
  descarga no coincide, el script se detiene sin escribir.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import tempfile
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIR = ROOT / "data" / "congelado"
MANIFEST = DIR / "manifest.json"
UA = "CantillonTracker/1.0 (https://github.com/1crisrock/Cantillon1)"

API = "https://apis.datos.gob.ar/series/api/series/?ids={ids}&limit=5000&format=json&metadata=full"

# Fuentes congeladas. `sha256_ficha`: hash fijado por una ficha aprobada (None si la ficha no lo fija).
FUENTES = {
    "cgi_imo": {
        "archivo": "cgi_323_1.csv",
        "url": ("https://infra.datos.gob.ar/catalog/sspm/dataset/323/distribution/323.1/download/"
                "distribucion-funcional-del-ingreso-respecto-al-pib-a-precios-basicos-por-rama-de-actividad.csv"),
        "publicacion": "datos.gob.ar, distribución 323.1 (INDEC, CGI por rama); misma edición que sh_VBP_VAB_09_26 (Q2, Q6)",
        "fecha_publicacion": "no_informada",
        "sha256_ficha": "ed0af42f8b4b3628a46abeefaea6b55c9a65895dc2c62bb539dd00bd327eda97",  # ficha Q3
        "ficha": "Q3",
    },
    "crosscheck_api_323_1": {
        "archivo": "api_series_323_1.json",
        "url": API.format(ids=",".join([
            "323.1_TOTAL_GENE_PB__20", "323.1_TOTAL_GENEADO__45", "323.1_TOTAL_GENEXTO__33",
            "323.1_TOTAL_GENEUTO__41", "323.1_TOTAL_GENEDAD__35"])),
        "publicacion": "apis.datos.gob.ar/series 323.1 (totales VAB, RTA, IMB, EBE, OINS)",
        "fecha_publicacion": "no_informada",
        "sha256_ficha": None,
        "ficha": None,
    },
    "crosscheck_api_53_1": {
        "archivo": "api_series_53_1.json",
        "url": API.format(ids="53.1_TRTA_0_0_37,53.1_EBE_0_0_27,53.1_TINSA_0_0_41"),
        "publicacion": "apis.datos.gob.ar/series 53.1 (participaciones sobre el VAB pb)",
        "fecha_publicacion": "no_informada",
        "sha256_ficha": None,
        "ficha": None,
    },
    "cgi_insumo_mano_obra": {
        "archivo": "serie_cgi_10_26.xls",
        "url": "https://www.indec.gob.ar/ftp/cuadros/economia/serie_cgi_10_26.xls",
        "publicacion": "INDEC, CGI e insumo de mano de obra por rama, serie_cgi edición oct-2026 (10_26); misma edición que el CSV 323.1",
        "fecha_publicacion": "no_informada",
        "sha256_ficha": "9fa0765c3f3b7e8ff3c87c06eff28ed5900a6e1286b84990cefe2eb9172cf30a",  # ficha Q4
        "ficha": "Q4",
    },
    "oferta_demanda": {
        "archivo": "sh_oferta_demanda_09_26.xls",
        "url": "https://www.indec.gob.ar/ftp/cuadros/economia/sh_oferta_demanda_09_26.xls",
        "publicacion": "INDEC, informe de avance del nivel de actividad, sh_oferta_demanda edición sep-2026 (09_26), cuadro 12",
        "fecha_publicacion": "no_informada",
        "sha256_ficha": "fbd4a5b6964cd49a1b5dd48c47b8af5bf3b238c4359503a55167806b8b74e55e",  # ficha IPN
        "ficha": "IPN",
    },
    "produccion": {
        "archivo": "sh_VBP_VAB_09_26.xls",
        "url": "https://www.indec.gob.ar/ftp/cuadros/economia/sh_VBP_VAB_09_26.xls",
        "publicacion": "INDEC, sh_VBP_VAB edición sep-2026 (09_26)",
        "fecha_publicacion": "2026-09-17",  # Last-Modified HTTP = «guardado» del xls (sesion1_borrador, Q6)
        "sha256_ficha": "6c9677e2f8b953648a9b2a2f3377c8e440d9921cb262fbd5d53877dd36a2a396",  # ficha VBP
        "ficha": "VBP",
        "fecha_descarga_previa": "2026-12-14",  # congelado en el PR #2, antes de este script
    },
    # Fuera del Hito A: solo la App C (experimental) lo usa. Se congela para que nada se descargue
    # en producción (regla 14, IMD-47). Es el mismo archivo que la app bajaba del FTP.
    "cou_2018": {
        "archivo": "sh_cou_08_21.xls",
        "url": "https://www.indec.gob.ar/ftp/cuadros/economia/sh_cou_08_21.xls",
        "publicacion": "INDEC, Cuadros de oferta y utilización 2018, sh_cou_08_21 (edición ago-2021); usado solo por la App C, experimental",
        "fecha_publicacion": "no_informada",
        "sha256_ficha": None,
        "ficha": None,
    },
    # Hito B: fuentes de 2023 para c, v y s (ficha PC). Todavía no las lee ningún motor.
    "cou_2023": {
        "archivo": "sh_cou_2023_06_26.xls",
        "url": "https://www.indec.gob.ar/ftp/cuadros/economia/sh_cou_2023_06_26.xls",
        "publicacion": "INDEC, Cuadros de oferta y utilización 2023, sh_cou_2023_06_26 (edición jun-2026)",
        "fecha_publicacion": "no_informada",
        "sha256_ficha": None,
        "ficha": "PC",
    },
    "capital_industria": {
        "archivo": "anexo_aci.xlsx",
        "url": "https://www.argentina.gob.ar/sites/default/files/2021/09/anexo_aci.xlsx",
        "publicacion": "CEP XXI, Documento de Trabajo N° 11 (Kejsefman y Maito, 2022), anexo de datos",
        "fecha_publicacion": "2022-03",
        "sha256_ficha": "0aff5b42388c189621855eba68a2d57468785ad74fbe8d76651962e86c9184fb",
        "fecha_descarga_previa": "2026-12-27",
        "ficha": "TG",
    },
    "stock_capital": {
        "archivo": "productividad_stock_capital_10_26.pdf",
        "url": "https://www.indec.gob.ar/ftp/cuadros/economia/productividad_stock_capital_10_26.pdf",
        "publicacion": "INDEC, Documento de trabajo N° 52, productividad 2016-2025 y stock de capital 2004-2025 (edición oct-2026), cuadros 9 y 10",
        "fecha_publicacion": "no_informada",
        "sha256_ficha": None,
        "ficha": "D4",
    },
    **{
        f"eph_2023_t{t}": {
            "archivo": f"EPH_usu_{t}_Trim_2023_txt.zip",
            "url": f"https://www.indec.gob.ar/ftp/cuadros/menusuperior/eph/EPH_usu_{t}_Trim_2023_txt.zip",
            "publicacion": f"INDEC, EPH, microdatos de uso público, trimestre {t} de 2023 (hogares e individuos)",
            "fecha_publicacion": "no_informada",
            "sha256_ficha": None,
            "ficha": "D2b",
        }
        for t in (1, 2, 3, 4)
    },
}


class FuenteError(Exception):
    pass


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def _descargar(url: str, destino: Path) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=120) as r:
        destino.write_bytes(r.read())
        return {"last_modified_http": r.headers.get("Last-Modified")}


def _json_canonico(path: Path) -> None:
    """Las respuestas de la API se guardan ordenadas para que el hash no dependa del formato."""
    data = json.loads(path.read_text(encoding="utf-8"))
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")


def leer_manifiesto() -> dict:
    if not MANIFEST.exists():
        return {"fuentes": {}}
    return json.loads(MANIFEST.read_text(encoding="utf-8"))


def verificar() -> list[str]:
    """Errores de verificación (lista vacía = todo bien). No usa la red."""
    man = leer_manifiesto()
    errores = []
    for clave, f in FUENTES.items():
        ent = man["fuentes"].get(clave)
        p = DIR / f["archivo"]
        if ent is None:
            errores.append(f"{clave}: falta en manifest.json")
        elif not p.exists():
            errores.append(f"{clave}: falta el archivo {f['archivo']}")
        elif sha256(p) != ent["sha256"]:
            errores.append(f"{clave}: SHA-256 de {f['archivo']} no coincide con el manifiesto")
        elif f["sha256_ficha"] and ent["sha256"] != f["sha256_ficha"]:
            errores.append(f"{clave}: el manifiesto no coincide con el hash fijado por la ficha {f['ficha']}")
    return errores


def congelar() -> None:
    DIR.mkdir(parents=True, exist_ok=True)
    man = leer_manifiesto()
    ahora = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    for clave, f in FUENTES.items():
        p = DIR / f["archivo"]
        if clave in man["fuentes"] and p.exists():
            print(f"= {clave}: ya congelado ({f['archivo']}), no se toca")
            continue
        if p.exists():
            if "fecha_descarga_previa" not in f:
                raise FuenteError(f"{clave}: {f['archivo']} ya existe pero no tiene fecha de descarga registrada")
            info, fecha = {"last_modified_http": None}, f["fecha_descarga_previa"]
        else:
            with tempfile.TemporaryDirectory() as tmp:
                t = Path(tmp) / f["archivo"]
                info = _descargar(f["url"], t)
                if t.suffix == ".json":
                    _json_canonico(t)
                h = sha256(t)
                if f["sha256_ficha"] and h != f["sha256_ficha"]:
                    raise FuenteError(f"{clave}: la descarga ({h[:12]}…) no coincide con la ficha {f['ficha']} "
                                      f"({f['sha256_ficha'][:12]}…). Hace falta una ficha nueva; no se escribe nada.")
                p.write_bytes(t.read_bytes())
            fecha = ahora
        h = sha256(p)
        if f["sha256_ficha"] and h != f["sha256_ficha"]:
            raise FuenteError(f"{clave}: {f['archivo']} no coincide con la ficha {f['ficha']}")
        man["fuentes"][clave] = {
            "archivo": f["archivo"], "url": f["url"], "sha256": h, "bytes": p.stat().st_size,
            "fecha_descarga": fecha,
            "publicacion": f["publicacion"], "fecha_publicacion": f["fecha_publicacion"],
            "last_modified_http": info["last_modified_http"], "ficha": f["ficha"],
        }
        print(f"+ {clave}: {f['archivo']} {h[:12]}…")
    man["generado"] = ahora
    man["nota"] = "Generado por scripts/congelar_fuentes.py (C4). No editar a mano: el motor verifica cada SHA-256."
    MANIFEST.write_text(json.dumps(man, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def live() -> int:
    """Compara con la versión vigente. Nunca cambia archivos ni resultados."""
    man = leer_manifiesto()
    cambios = 0
    with tempfile.TemporaryDirectory() as tmp:
        for clave, f in FUENTES.items():
            t = Path(tmp) / f["archivo"]
            try:
                _descargar(f["url"], t)
            except Exception as exc:  # se informa; no hay fallback silencioso
                print(f"? {clave}: no se pudo descargar ({type(exc).__name__}: {exc})")
                cambios += 1
                continue
            if t.suffix == ".json":
                _json_canonico(t)
            congelado = man["fuentes"].get(clave, {}).get("sha256")
            if sha256(t) == congelado:
                print(f"= {clave}: igual a la versión congelada")
            else:
                print(f"! {clave}: la fuente vigente difiere de la congelada (posible revisión del INDEC)")
                cambios += 1
    return 1 if cambios else 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--congelar", action="store_true")
    g.add_argument("--live", action="store_true")
    a = ap.parse_args()
    if a.live:
        return live()
    if a.congelar:
        try:
            congelar()
        except FuenteError as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            return 2
    errores = verificar()
    for e in errores:
        print(f"ERROR: {e}", file=sys.stderr)
    if not errores:
        print("OK: todas las fuentes congeladas coinciden con manifest.json")
    return 1 if errores else 0


if __name__ == "__main__":
    sys.exit(main())
