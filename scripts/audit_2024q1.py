"""Chequeos de un trimestre de la cuenta convencional (C8): corre el motor y muestra sus controles.

Los valores, los cocientes y los controles salen de python/cuenta (fichas Q9, D1a y VAL), sobre archivos congelados con SHA-256.
Lo único propio es el contraste con las series de la API de datos.gob.ar (323.1 y 53.1), también congeladas; para eso, y solo para comparar,
divide EBE / VAB.
c, v, s, s/v, c/v y p' no se calculan por trimestre: null, con estado no_disponible.
Fuera de 2024-T1 solo corre la capa convencional: la participación laboral ajustada y α salen no_disponible (ficha Q9).

Un único JSON por stdout; el registro va en `log` y la traza del motor, nodo por nodo, en `trace`.

    python3 scripts/audit_2024q1.py [--quarter 2024-Q1] [--lang es|en]
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from python.cuenta import contrato, convencional, fuentes, negativas  # noqa: E402

CSV_URL = (
    "https://infra.datos.gob.ar/catalog/sspm/dataset/323/distribution/323.1/"
    "download/distribucion-funcional-del-ingreso-respecto-al-pib-a-precios-"
    "basicos-por-rama-de-actividad.csv"
)

CROSSCHECK_SERIES = {
    "323.1_TOTAL_GENE_PB__20": "vab_api",
    "323.1_TOTAL_GENEADO__45": "rta_api",
    "53.1_TRTA_0_0_37": "rta_pct_api",
    "53.1_EBE_0_0_27": "ebe_pct_api",
}
QUARTER_DATE = {"Q1": "01", "Q2": "04", "Q3": "07", "Q4": "10"}

SERIES_REL_TOL = 1e-6       # motor contra la serie de la API (misma publicación)
PCT_REL_TOL = 1e-6          # cocientes contra la serie 53.1
BENCH_TOL = 1e-4            # EBE/RTA contra EBE_PCT/RTA_PCT
OBSERVADAS = {"vab": "VAB", "rta": "RTA", "imb": "IMB", "otros_imp": "OINS", "ebe": "EBE"}
MARXISTAS = ("c", "v", "s", "s_v", "c_v", "p_prime")


# Textos del registro y de los controles. Mismas claves en los dos idiomas (test_audit_script.py).
TEXTOS = {
    "es": {
        "log1": "[1/6] FUENTES :: {n} archivos del INDEC congelados, con su huella SHA-256 verificada",
        "log2": "[2/6] CUENTA :: {q} tal como la publica el INDEC — VAB={vab} RTA={rta} IMB={imb} OTROS_IMP={otros} EBE={ebe} M ARS",
        "log3": "[3/6] OTRAS SERIES :: VAB, RTA y porcentajes (323.1 y 53.1), {r} con el motor — Δ rel ≤ {tol} → {ok}",
        "coincide": "coinciden", "no_coincide": "NO coinciden",
        "log3_sin": "[3/6] OTRAS SERIES :: no disponibles ({e}) — se marca WARN",
        "log4": "[4/6] CONTROLES DEL MOTOR :: {x} de {y} en orden · VAB = RTA + IMB + OTROS_IMP + EBE, residuo {res} M ARS ({pct} %) → {ok}",
        "log5": "[5/6] INDICADORES :: RTA/VAB = {a} · participación laboral ajustada, rama por rama = {b} · EBE/RTA = {c} (referencia bruta, no es s/v)",
        "log6": "[6/6] CATEGORÍAS MARXISTAS :: c, v, s, s/v, c/v y p′ NO DISPONIBLES por trimestre · errores puestos a propósito y detectados: {x} de {y} → {ok}",
        "fuera": "no disponible",
        "fuentes": "Los archivos del INDEC son los originales", "fuentes_esp": "{n} huellas SHA-256", "fuentes_obt": "{n} coinciden",
        "api_vab": "El valor agregado coincide con la serie 323.1", "api_rta": "Las remuneraciones coinciden con la serie 323.1",
        "api_rta_pct": "RTA / VAB coincide con la serie 53.1", "api_ebe_pct": "EBE / VAB coincide con la serie 53.1",
        "benchmark_ebe_rta": "EBE / RTA coincide con los porcentajes de la serie 53.1",
        "carga_cgi": "Las partes suman el valor agregado, en el total y en cada rama",
        "misma_edicion_cgi": "La planilla por rama y el archivo principal son la misma edición",
        "agregacion": "Las ramas suman el total",
        "entre_fuentes": "El valor agregado de 2024 coincide con el cuadro de producción",
        "precios_mercado": "Valor agregado más impuestos a los productos da el PIB de 2024",
        "cobertura": "Cada rama tiene su lugar en todas las fuentes",
        "tol_abs": "diferencia de hasta {x} (en millones de pesos)", "tol_pct": "diferencia de hasta {x} %", "tol_0": "sin diferencia", "sin_faltantes": "ninguna rama sin asignar",
        "obt_mm": "diferencia máxima {x} (comparaciones: {n})", "obt_ramas": "ninguna",
        "negativas": "El motor rechaza cinco errores puestos a propósito", "neg_esp": "5 rechazados", "neg_obt": "{x} rechazados",
        "neg_det": "calcular c como resto del valor agregado; dar un número a lo no disponible; mezclar bases o ramas; contar dos veces el desgaste; que α cambie otra cosa",
    },
    "en": {
        "log1": "[1/6] SOURCES :: {n} frozen INDEC files, SHA-256 fingerprint verified",
        "log2": "[2/6] ACCOUNT :: {q} as published by INDEC — VAB={vab} RTA={rta} IMB={imb} OTROS_IMP={otros} EBE={ebe} M ARS",
        "log3": "[3/6] OTHER SERIES :: VAB, RTA and percentages (323.1 and 53.1) {r} the engine — rel Δ ≤ {tol} → {ok}",
        "coincide": "match", "no_coincide": "DO NOT match",
        "log3_sin": "[3/6] OTHER SERIES :: not available ({e}) — marked WARN",
        "log4": "[4/6] ENGINE CHECKS :: {x} of {y} in order · VAB = RTA + IMB + OTROS_IMP + EBE, residual {res} M ARS ({pct} %) → {ok}",
        "log5": "[5/6] INDICATORS :: RTA/VAB = {a} · adjusted labor share, industry by industry = {b} · EBE/RTA = {c} (gross benchmark, not s/v)",
        "log6": "[6/6] MARXIAN CATEGORIES :: c, v, s, s/v, c/v and p′ NOT AVAILABLE by quarter · errors planted on purpose and caught: {x} of {y} → {ok}",
        "fuera": "not available",
        "fuentes": "The INDEC files are the original ones", "fuentes_esp": "{n} SHA-256 fingerprints", "fuentes_obt": "{n} match",
        "api_vab": "Value added matches series 323.1", "api_rta": "Compensation of employees matches series 323.1",
        "api_rta_pct": "RTA / VAB matches series 53.1", "api_ebe_pct": "EBE / VAB matches series 53.1",
        "benchmark_ebe_rta": "EBE / RTA matches the percentages in series 53.1",
        "carga_cgi": "The parts add up to value added, in total and in each industry",
        "misma_edicion_cgi": "The industry spreadsheet and the main file are the same edition",
        "agregacion": "The industries add up to the total",
        "entre_fuentes": "Value added for 2024 matches the production table",
        "precios_mercado": "Value added plus taxes on products gives 2024 GDP",
        "cobertura": "Every industry has its place in all sources",
        "tol_abs": "difference of up to {x} (in million pesos)", "tol_pct": "difference of up to {x}%", "tol_0": "no difference", "sin_faltantes": "no unassigned industry",
        "obt_mm": "largest difference {x} (comparisons: {n})", "obt_ramas": "none",
        "negativas": "The engine rejects five errors planted on purpose", "neg_esp": "5 rejected", "neg_obt": "{x} rejected",
        "neg_det": "computing c as what is left of value added; giving a number to what is not available; mixing bases or industries; counting wear twice; α changing something else",
    },
}


class AuditError(RuntimeError):
    pass


def quarter_to_date(quarter: str) -> str:
    year, q = quarter.split("-")
    return f"{year}-{QUARTER_DATE[q]}-01"


def condicion(quarter: str) -> str:
    """Estado del dato según el anexo del INDEC de septiembre de 2026 (ficha Q9)."""
    anio = int(quarter[:4])
    return "definitivo" if anio <= 2023 else "provisorio" if anio == 2024 else "preliminar"


def _leer_crosscheck() -> list[dict]:
    c = contrato.cargar()
    return [json.loads(fuentes.verificar(c, k).ruta.read_text(encoding="utf-8"))
            for k in ("crosscheck_api.serie_323_1", "crosscheck_api.serie_53_1")]


def fetch_crosscheck(quarter: str) -> dict[str, float]:
    """Valores del trimestre en las respuestas congeladas de la API de series."""
    target = quarter_to_date(quarter)
    out: dict[str, float] = {}
    for payload in _leer_crosscheck():
        rows = [r for r in payload.get("data") or [] if r and r[0] == target]
        if not rows:
            continue
        values = rows[0][1:]
        for i, fm in enumerate((payload.get("meta") or [])[1:]):
            key = CROSSCHECK_SERIES.get((fm.get("field") or {}).get("id", ""))
            if key and i < len(values) and values[i] is not None:
                out[key] = float(values[i])
    if not out:
        raise AuditError(f"series API congelada sin datos para {quarter}")
    return out


def _numero(x, digits: int) -> float | None:
    """Texto o Decimal del motor a número para el JSON. None sigue siendo None (regla 2)."""
    return None if x is None else round(float(x), digits)


def _emit(doc: dict) -> None:
    # dumps before writing: allow_nan=False must fail before any partial output
    sys.stdout.write(json.dumps(doc, ensure_ascii=False, allow_nan=False))


def _rel_close(a: float | None, b: float | None, tol: float) -> bool:
    if a is None or b is None:
        return False
    return abs(a - b) / max(abs(a), abs(b), 1.0) <= tol


def run_audit(quarter: str, lang: str = "es") -> dict:
    es = lang == "es"
    t = {k: v.replace("{q}", quarter.replace("-Q", "-T") if es else quarter) for k, v in TEXTOS[lang].items()}

    def loc(s: str) -> str:  # 1,234.56 -> 1.234,56 en español
        return s.translate(str.maketrans(",.", ".,")) if es else s

    def fmt(x: float | None, digits: int = 2) -> str:
        return "—" if x is None else loc(f"{x:,.{digits}f}")

    log: list[str] = []
    checks: list[dict] = []

    def check(cid: str, expected: str, actual: str, ok: bool, warn: bool = False, detail: str = "") -> None:
        checks.append({"id": cid, "label": t[cid], "expected": expected, "actual": actual,
                       "status": "ok" if ok else "warn" if warn else "fail", **({"detail": detail} if detail else {})})

    # 1 — motor: verifica cada archivo contra el contrato antes de leer; si uno no coincide, lanza un error.
    cuenta = convencional.trimestre(quarter.replace("-Q", "-T"))
    n_fuentes = len(fuentes.verificar_todas(contrato.cargar()))
    ind = cuenta.indicadores
    log.append(t["log1"].format(n=n_fuentes))
    check("fuentes", t["fuentes_esp"].format(n=n_fuentes), t["fuentes_obt"].format(n=n_fuentes), True)
    obs = {k: _numero(cuenta.valores[v][None].monto, 2) for k, v in OBSERVADAS.items()}
    log.append(t["log2"].format(vab=fmt(obs["vab"]), rta=fmt(obs["rta"]), imb=fmt(obs["imb"]), otros=fmt(obs["otros_imp"]), ebe=fmt(obs["ebe"])))
    part_salarial = _numero(ind["participacion_salarial"]["valor"], 6)
    ebe_rta = _numero(ind["benchmark_excedente"]["valor"], 6)

    # 2 — contraste con las series de la API: los porcentajes los publica el INDEC, no se calculan acá.
    vab, rta = (_numero(cuenta.valores[v][None].monto, 6) for v in ("VAB", "RTA"))
    ebe_pct = _numero(cuenta.valores["EBE"][None].monto / cuenta.valores["VAB"][None].monto, 9) if vab else None
    exactos = {"rta": _numero(ind["participacion_salarial"]["valor"], 9), "ebe_rta": _numero(ind["benchmark_excedente"]["valor"], 9)}
    try:
        api = fetch_crosscheck(quarter)
        ebe_rta_api = api["ebe_pct_api"] / api["rta_pct_api"] if api.get("rta_pct_api") and "ebe_pct_api" in api else None
        pares = [("api_vab", vab, api.get("vab_api"), SERIES_REL_TOL, 2), ("api_rta", rta, api.get("rta_api"), SERIES_REL_TOL, 2),
                 ("api_rta_pct", exactos["rta"], api.get("rta_pct_api"), PCT_REL_TOL, 6), ("api_ebe_pct", ebe_pct, api.get("ebe_pct_api"), PCT_REL_TOL, 6),
                 ("benchmark_ebe_rta", exactos["ebe_rta"], ebe_rta_api, BENCH_TOL, 6)]
        for cid, propio, serie, tol, digitos in pares:
            check(cid, fmt(serie, digitos), fmt(propio, digitos), _rel_close(propio, serie, tol))
        coincide = all(_rel_close(a, b, tol) for _, a, b, tol, _ in pares)
        log.append(t["log3"].format(r=t["coincide" if coincide else "no_coincide"], tol=f"{SERIES_REL_TOL:g}", ok="OK" if coincide else "FAIL"))
    except AuditError as exc:
        for cid in ("api_vab", "api_rta", "api_rta_pct", "api_ebe_pct", "benchmark_ebe_rta"):
            check(cid, "—", "—", False, warn=True, detail=str(exc))
        log.append(t["log3_sin"].format(e=exc))

    # 3 — controles del motor, con la tolerancia del contrato o de sus fichas.
    for cid, r in cuenta.controles.items():
        if not r.tolerancia:
            check(cid, t["sin_faltantes"], t["obt_ramas"] if r.ok else str(len(r.errores)), r.ok, detail="; ".join(r.errores[:3]))
            continue
        tope, absoluta = float(r.tolerancia["valor"]), r.tolerancia["tipo"] == "absoluta_millones_ars"
        esperado = t["tol_0"] if tope == 0 else t["tol_abs" if absoluta else "tol_pct"].format(x=loc(f"{tope:g}"))
        difs = [abs(float(f["diferencia"])) for f in r.filas if f["diferencia"] is not None]
        check(cid, esperado, t["obt_mm"].format(n=len(r.filas), x=fmt(max(difs, default=None), 6)), r.ok, detail="; ".join(r.errores[:3]))
    total = next(f for f in cuenta.controles["carga_cgi"].filas if f["rama"] == "total")
    residuo = _numero(total["diferencia"], 6)
    residuo_pct = None if residuo is None or not vab else round(abs(residuo) / abs(vab) * 100, 8)
    en_orden = sum(r.ok for r in cuenta.controles.values())
    controles_ok = en_orden == len(cuenta.controles)
    log.append(t["log4"].format(x=en_orden, y=len(cuenta.controles), res=fmt(residuo), pct=fmt(residuo_pct, 6), ok="OK" if controles_ok else "FAIL"))

    # 4 — indicadores que dependen de D1a: solo 2024-T1 (Q9) y solo si los controles del motor pasan (VAL).
    aj, esc = ind["participacion_laboral_ajustada"], (ind.get("participacion_laboral_alpha") or {}).get("escenarios") or {}
    ajustada = _numero(aj["valor"], 6) if controles_ok else None
    estado_aj = aj["estado"] if controles_ok else "bloqueado"
    alfas = {k: _numero(esc[a]["valor"], 6) if controles_ok and a in esc else None
             for k, a in (("participacion_alfa_0", "0"), ("participacion_alfa_05", "0.5"), ("participacion_alfa_1", "1"))}
    log.append(t["log5"].format(a=fmt(part_salarial, 4), b=t["fuera"] if ajustada is None else fmt(ajustada, 4), c=fmt(ebe_rta, 4)))

    # 5 — pruebas negativas.
    neg = negativas.correr()
    detectadas = sum(neg.values())
    check("negativas", t["neg_esp"], t["neg_obt"].format(x=detectadas), detectadas == len(neg), detail=t["neg_det"])
    log.append(t["log6"].format(x=detectadas, y=len(neg), ok="OK" if detectadas == len(neg) else "FAIL"))

    def estado(valor, normal: str) -> str:
        return normal if valor is not None else "no_disponible" if controles_ok else "bloqueado"

    return {
        "engine": "cuenta",
        "script": "scripts/audit_2024q1.py",
        "quarter": quarter,
        "condicion": condicion(quarter),
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "source": {
            "dataset": "CGI-IMO",
            "distribution": "323.1 (INDEC / datos.gob.ar)",
            "crosscheck": "series API 323.1 + 53.1 (INDEC / datos.gob.ar)",
            "csv_url": CSV_URL,
            "archivo": "data/congelado/cgi_323_1.csv",
            "unit": "M ARS",
        },
        "log": log,
        "checks": checks,
        "metrics": {
            **obs,
            **{k: None for k in MARXISTAS},          # nunca un número por trimestre
            "ebe_rta": _numero(ind["benchmark_excedente"]["valor"], 4),
            "participacion_salarial": part_salarial,
            "participacion_ajustada": ajustada,
            **alfas,
            "cobertura_pct": _numero(float(aj["cobertura"]["ratio_vab"]) * 100, 1) if ajustada is not None else None,
            "identity_residual": residuo,
            "identity_pct": residuo_pct,
        },
        # Estado de cada métrica, para que la interfaz no lo infiera (C9). `requisitos`: qué le falta a lo no disponible.
        "estados": {
            **{k: "publicado" for k in OBSERVADAS},
            "participacion_salarial": estado(part_salarial, "calculado"),
            "ebe_rta": estado(ebe_rta, "calculado"),
            "participacion_ajustada": estado_aj,
            **{k: estado(v, "escenario") for k, v in alfas.items()},
            **{k: "no_disponible" for k in MARXISTAS},
        },
        "requisitos": {n: d.get("requiere") or [d.get("motivo")] for n, d in ind.items() if d["estado"] == "no_disponible"},
        "trace": cuenta.traza.nodos,
        "status": "ok" if all(ck["status"] != "fail" for ck in checks) else "fail",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Chequeos de un trimestre de la cuenta convencional")
    parser.add_argument("--quarter", default="2024-Q1", help="trimestre, YYYY-Qn (por defecto 2024-Q1)")
    parser.add_argument("--lang", choices=sorted(TEXTOS), default="es", help="idioma del registro y de los controles")
    args = parser.parse_args()

    quarter = args.quarter.strip().upper()
    base = {"engine": "cuenta", "script": "scripts/audit_2024q1.py", "quarter": quarter, "status": "error", "checks": [], "metrics": {}}
    parts = quarter.split("-")
    if not (len(parts) == 2 and parts[0].isdigit() and len(parts[0]) == 4 and parts[1] in QUARTER_DATE):
        _emit({**base, "log": [f"INVALID ARGUMENTS :: quarter={args.quarter!r}"], "error": "invalid quarter (expected YYYY-Qn)"})
        return
    try:
        result = run_audit(quarter, args.lang)
    except Exception as exc:  # noqa: BLE001 — siempre un JSON por stdout; el error se muestra, no se oculta
        _emit({**base, "log": [f"ERROR :: {exc}"], "error": str(exc)})
        return
    _emit(result)


if __name__ == "__main__":
    main()
