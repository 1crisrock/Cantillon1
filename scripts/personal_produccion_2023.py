"""Proporción de la masa salarial que corresponde a personal de producción, por rama, con la EPH 2023 (fichas D2 y D2b).

Lee los ZIP congelados y escribe data/congelado/personal_produccion_2023.json: proporciones, no montos. El motor lee ese archivo.

Uso:
    python3 scripts/personal_produccion_2023.py             # compara con el archivo guardado
    python3 scripts/personal_produccion_2023.py --escribir
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import sys
import zipfile
from pathlib import Path

import yaml

RAIZ = Path(__file__).resolve().parent.parent
DIR = RAIZ / "data" / "congelado"
SALIDA = DIR / "personal_produccion_2023.json"


def _actividad(codigo: str) -> int | None:
    """CAES a dos dígitos. La EPH guarda 2 o 4 dígitos y pierde los ceros a la izquierda (101 = 0101; 1 = 01)."""
    c = (codigo or "").strip()
    if not c.isdigit():
        return None
    return int(c) if len(c) <= 2 else int(c.zfill(4)[:2])


def _rama(actividad: int | None, estatal: bool, eph: dict) -> str | None:
    if actividad is None:
        return None
    for rama, intervalos in eph["ramas"].items():
        if any(a <= actividad <= b for a, b in intervalos):
            return rama.replace("_privada", "_publica") if estatal and rama in eph["solo_privado"] else rama
    return None


def calcular() -> dict:
    spec = yaml.safe_load((RAIZ / "spec" / "cuenta_marxista_2023.yaml").read_text(encoding="utf-8"))
    eph, manifiesto = spec["eph"], json.loads((DIR / "manifest.json").read_text(encoding="utf-8"))["fuentes"]
    ramas = list(eph["ramas"]) + [r.replace("_privada", "_publica") for r in eph["solo_privado"]]   # las públicas, solo para la sensibilidad de D2
    horas = {r: [0.0, 0.0] for r in ramas}                        # no asalariados: [cuenta propia, total] (sensibilidad de LV, duda 2)
    casos, sin_codigo, partes, hashes = dict.fromkeys(ramas, 0), 0, {r: {"d2": [], "d2b": []} for r in ramas}, {}
    for clave in spec["fuentes"]["eph"]:
        ruta = DIR / manifiesto[clave]["archivo"]
        hashes[clave] = hashlib.sha256(ruta.read_bytes()).hexdigest()
        if hashes[clave] != manifiesto[clave]["sha256"]:
            raise SystemExit(f"ERROR: {ruta.name} no coincide con el manifiesto")
        suma = {r: [0.0, 0.0, 0.0] for r in ramas}
        with zipfile.ZipFile(ruta) as z:
            nombre, = [n for n in z.namelist() if "individual" in n.lower() and n.lower().endswith(".txt")]
            with z.open(nombre) as f:
                for fila in csv.DictReader(io.TextIOWrapper(f, encoding="latin-1"), delimiter=";"):
                    if fila["ESTADO"] != "1":                                        # ocupados
                        continue
                    if fila["CAT_OCUP"] in ("1", "2", "4"):                          # patrones, cuenta propia, familiares sin sueldo
                        rama, h = _rama(_actividad(fila["PP04B_COD"]), False, eph), float(fila["PP3E_TOT"] or 0)
                        if rama is not None and 0 < h < 999:
                            horas[rama][1] += h * float(fila["PONDERA"])
                            horas[rama][0] += h * float(fila["PONDERA"]) * (fila["CAT_OCUP"] == "2")
                        continue
                    if fila["CAT_OCUP"] != "3":
                        continue
                    ingreso, peso = float(fila["P21"] or 0), float(fila["PONDIIO"] or 0)
                    rama = _rama(_actividad(fila["PP04B_COD"]), fila["PP04A"] == "1", eph)
                    if rama is None or ingreso <= 0 or peso <= 0:
                        continue
                    ocupacion = fila["PP04D_COD"].strip().zfill(5) if fila["PP04D_COD"].strip().isdigit() else None
                    if ocupacion is None or ocupacion.startswith("99"):             # 99: ocupación sin especificar
                        sin_codigo += 1
                        continue
                    masa = ingreso * peso
                    d2 = ocupacion[:2] not in eph["no_produccion_d2"]
                    d2b = d2 and ocupacion[2] not in eph["d2b"]["tercer_digito"] and ocupacion[:2] not in eph["d2b"]["empieza_con"]
                    casos[rama] += 1
                    suma[rama][0] += masa
                    suma[rama][1] += masa * d2
                    suma[rama][2] += masa * d2b
        for r in ramas:
            if suma[r][0] <= 0:
                raise SystemExit(f"ERROR: {clave}: la rama {r} no tiene casos")
            partes[r]["d2"].append(suma[r][1] / suma[r][0])
            partes[r]["d2b"].append(suma[r][2] / suma[r][0])
    return {
        "nota": "Generado por scripts/personal_produccion_2023.py. Proporciones de la masa salarial, no montos. No editar a mano.",
        "fuentes_sha256": hashes, "sin_codigo_de_ocupacion": sin_codigo,
        "ramas": {r: {"asalariados_d2b": round(sum(partes[r]["d2b"]) / 4, 10), "cuentapropistas_d2": round(sum(partes[r]["d2"]) / 4, 10),
                      **({"horas_cuenta_propia": round(horas[r][0] / horas[r][1], 10)} if horas[r][1] else {}), "casos": casos[r]} for r in ramas},
    }


def main() -> int:
    texto = json.dumps(calcular(), ensure_ascii=False, indent=1) + "\n"
    if "--escribir" in sys.argv[1:]:
        SALIDA.write_text(texto, encoding="utf-8")
        print(texto)
        return 0
    igual = SALIDA.exists() and SALIDA.read_text(encoding="utf-8") == texto
    print("OK: coincide con los microdatos" if igual else "ERROR: no coincide con los microdatos")
    return 0 if igual else 1


if __name__ == "__main__":
    sys.exit(main())
