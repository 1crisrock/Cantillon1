"""Transcribe el stock de capital de la industria (Kejsefman y Maito, 2022, planilla congelada) y el uso de la capacidad (INDEC) a un JSON.

No calcula nada. El motor lee el JSON; no necesita openpyxl.

Uso:
    python3 scripts/transcribir_capital_industria.py             # compara la planilla con el JSON guardado
    python3 scripts/transcribir_capital_industria.py --escribir  # genera el JSON
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

DIR = Path(__file__).resolve().parent.parent / "data" / "congelado"
PLANILLA = DIR / "anexo_aci.xlsx"
SALIDA = DIR / "capital_industria.json"
# INDEC, utilización de la capacidad instalada en la industria, nivel general, enero a diciembre. Copiado a mano del cuadro 1 de cada informe.
USO = {
    "2020": {"valores": [56.1, 59.4, 51.6, 42.0, 46.4, 53.3, 56.8, 58.4, 60.8, 61.8, 63.3, 58.4],
             "url": "https://www.indec.gob.ar/uploads/informesdeprensa/capacidad_03_217A304417BF.pdf"},
    "2023": {"valores": [62.0, 65.0, 67.3, 68.9, 67.8, 68.6, 65.0, 67.9, 67.9, 65.3, 66.4, 54.9],
             "url": "https://www.indec.gob.ar/uploads/informesdeprensa/capacidad_05_24A2AB3E6E46.pdf"},
}


def transcribir() -> dict:
    import openpyxl
    hoja = openpyxl.load_workbook(PLANILLA, data_only=True, read_only=True)["anexo 1"]
    filas = list(hoja.iter_rows(values_only=True))
    e = next(i for i, f in enumerate(filas) if "Sector" in f)
    a, s, k = (filas[e].index(x) for x in ("Año", "Sector", "K"))
    stock = {str(f[a]): f[k] for f in filas[e + 1:] if f[s] == "Industria manufacturera"}
    if list(stock) != [str(x) for x in range(2002, 2021)] or not all(isinstance(x, (int, float)) for x in stock.values()):
        raise SystemExit("la planilla no tiene la serie esperada 2002-2020")
    return {
        "fuente": PLANILLA.name, "fuente_sha256": hashlib.sha256(PLANILLA.read_bytes()).hexdigest(),
        "documento": "Kejsefman y Maito (2022), Documento de Trabajo del CEP XXI N° 11, cuadro 7",
        "stock_neto_millones_de_pesos_de_2004": stock,
        "uso_capacidad_pct": USO,
    }


if __name__ == "__main__":
    doc = json.dumps(transcribir(), ensure_ascii=False, indent=1) + "\n"
    if "--escribir" in sys.argv:
        SALIDA.write_text(doc, encoding="utf-8")
    elif SALIDA.read_text(encoding="utf-8") != doc:
        raise SystemExit("capital_industria.json no coincide con la planilla congelada")
    print("OK")
