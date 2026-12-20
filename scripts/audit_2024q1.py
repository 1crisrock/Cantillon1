"""Backtest audit — the conventional account of one quarter, from frozen INDEC sources.

For a single quarter (default 2024-Q1), reads the frozen sources (SHA-256 verified
against the contract) and reports the conventional account as published:

  primary source : CGI-IMO distribution CSV (dataset 323.1), data/congelado/cgi_323_1.csv
  cross-check    : series API 323.1 (VAB, RTA) + 53.1, frozen responses

Accounting closure (INDEC national accounts):

  VAB = RTA + IMB + OTROS_IMP + EBE        (exact, no residual)

Conventional indicators: RTA/VAB, (RTA + alpha·IMB)/VAB as a scenario (alpha = sensitivity
of D1a, not variable capital) and EBE/RTA as a gross benchmark (not s/v).
c, v, s, s/v, c/v and p' are NOT computed (null, estado no_disponible): they need D1b–D6
and advanced capital. Each metric carries its state in `estados`.

Contract: a single JSON document on stdout, structured log inside `log`,
no other output on stdout (logs/progress never printed bare — project
convention so the Next.js bridge can JSON.parse(stdout)).

Usage:
    python3 scripts/audit_2024q1.py [--quarter 2024-Q1] [--alpha 0.5]
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

# Primary source: CGI-IMO functional income distribution, economy-wide totals
# (total_general_* columns), quarterly, 2016-Q1 .. latest — published by INDEC
# through the datos.gob.ar catalog.
CSV_URL = (
    "https://infra.datos.gob.ar/catalog/sspm/dataset/323/distribution/323.1/"
    "download/distribucion-funcional-del-ingreso-respecto-al-pib-a-precios-"
    "basicos-por-rama-de-actividad.csv"
)
SERIES_API = "https://apis.datos.gob.ar/series/api/series/"

# Independent cross-check series (full precision over the API, unlike the
# rounded values stored by the Mongo ingestion path).
CROSSCHECK_SERIES = {
    "323.1_TOTAL_GENE_PB__20": "vab_api",
    "323.1_TOTAL_GENEADO__45": "rta_api",
    "53.1_TRTA_0_0_37": "rta_pct_api",
    "53.1_EBE_0_0_27": "ebe_pct_api",
}

CSV_COLUMNS = {
    "VAB_pb": "total_general_vab_pb",
    "RTA": "total_general_remuneracion_trabajo_asalariado",
    "IMB": "total_general_ingreso_bruto_mixto",
    "OTROS_IMP": "total_general_imp_net_sub_actividad",
    "EBE": "total_general_excedente_explotacion_bruto",
}

QUARTER_DATE = {"Q1": "01", "Q2": "04", "Q3": "07", "Q4": "10"}

IDENTITY_PCT_TOL = 0.01     # |residual|/VAB <= 0.01 % (accounting closure)
SERIES_REL_TOL = 1e-6       # CSV vs series-API agreement (same publication)
PCT_REL_TOL = 1e-6          # computed shares vs 53.1 % series
BENCH_TOL = 1e-4            # EBE/RTA vs EBE_PCT/RTA_PCT


class AuditError(RuntimeError):
    pass


def _http_get(url: str, timeout: int = 30) -> bytes:
    req = urllib.request.Request(
        url,
        headers={
            "Accept": "*/*",
            "User-Agent": "CantillonTracker/1.0 (https://github.com/1crisrock/Cantillon1)",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.read()
    except Exception as exc:  # noqa: BLE001 — surfaced as structured audit error
        raise AuditError(f"fetch failed: {url}: {exc}") from exc


def quarter_to_date(quarter: str) -> str:
    year, q = quarter.split("-")
    return f"{year}-{QUARTER_DATE[q]}-01"


def _leer_congelado(clave: str) -> bytes:
    """Fuente congelada con hash verificado contra el contrato (C4, regla 14; feedback de Pablo, objeción 4).

    El backtesting ya no descarga nada: lee los mismos archivos que el motor de la cuenta.
    """
    from python.cuenta import contrato, fuentes
    return fuentes.verificar(contrato.cargar(), clave).ruta.read_bytes()


def _leer_csv() -> bytes:
    return _leer_congelado("cgi_imo")


def _leer_crosscheck() -> list[dict]:
    return [json.loads(_leer_congelado(k).decode("utf-8"))
            for k in ("crosscheck_api.serie_323_1", "crosscheck_api.serie_53_1")]


def fetch_csv_row(quarter: str) -> dict[str, float]:
    """Pull the quarter's economy-wide totals from the frozen CGI-IMO CSV."""
    raw = _leer_csv()
    text = raw.decode("utf-8-sig", errors="replace")
    target = quarter_to_date(quarter)
    for row in csv.DictReader(io.StringIO(text)):
        if (row.get("indice_tiempo") or "").strip() == target:
            out: dict[str, float] = {}
            for var, col in CSV_COLUMNS.items():
                cell = (row.get(col) or "").strip()
                if cell == "":
                    raise AuditError(f"CSV row {target} has empty column {col!r}")
                out[var] = float(cell)
            return out
    raise AuditError(f"quarter {quarter} ({target}) not present in CGI-IMO CSV")


def fetch_crosscheck(quarter: str) -> dict[str, float]:
    """Independent values from the frozen series-API responses for the same quarter."""
    target = quarter_to_date(quarter)
    out: dict[str, float] = {}
    for payload in _leer_crosscheck():
        rows = [r for r in payload.get("data") or [] if r and r[0] == target]
        if not rows:
            continue
        values = rows[0][1:]
        field_metas = (payload.get("meta") or [])[1:]
        for i, fm in enumerate(field_metas):
            sid = (fm.get("field") or {}).get("id", "")
            key = CROSSCHECK_SERIES.get(sid)
            if key and i < len(values) and values[i] is not None:
                out[key] = float(values[i])
    if not out:
        raise AuditError(f"series API congelada sin datos para {quarter}")
    return out


def _ratio(num: float, den: float) -> float | None:
    """num / den, or None when the denominator is 0 (never NaN in the JSON, H18)."""
    return num / den if den else None


def _round(x: float | None, digits: int) -> float | None:
    return None if x is None else round(x, digits)


def _fmt4(x: float | None) -> str:
    return "—" if x is None else f"{x:.4f}"


def _emit(doc: dict) -> None:
    # dumps before writing: allow_nan=False must fail before any partial output
    sys.stdout.write(json.dumps(doc, ensure_ascii=False, allow_nan=False))


def _rel_close(a: float, b: float, tol: float) -> bool:
    scale = max(abs(a), abs(b), 1.0)
    return abs(a - b) / scale <= tol


def run_audit(quarter: str, alpha: float) -> dict:
    log: list[str] = []
    checks: list[dict] = []

    def check(cid: str, label: str, expected, actual, ok: bool, warn: bool = False,
              detail: str = "") -> None:
        checks.append({
            "id": cid,
            "label": label,
            "expected": expected,
            "actual": actual,
            "status": "warn" if (warn and not ok) else ("ok" if ok else "fail"),
            **({"detail": detail} if detail else {}),
        })

    def fmt(x: float) -> str:
        return f"{x:,.2f}"

    # 1 — primary source -----------------------------------------------------
    log.append(f"[1/6] FUENTE PRIMARIA :: CGI-IMO 323.1 congelado (data/congelado/cgi_323_1.csv, SHA-256 verificado)")
    row = fetch_csv_row(quarter)
    vab, rta = row["VAB_pb"], row["RTA"]
    imb, otros_imp, ebe = row["IMB"], row["OTROS_IMP"], row["EBE"]
    log.append(
        f"[2/6] FUENTE PRIMARIA :: {quarter} tal como lo publica la CGI — "
        f"VAB={fmt(vab)} RTA={fmt(rta)} IMB={fmt(imb)} OTROS_IMP={fmt(otros_imp)} EBE={fmt(ebe)} M ARS"
    )
    check("csv_row", f"Fila {quarter} en CSV primario 323.1", "presente",
          f"{quarter} (5 variables)", True)

    # 2 — independent cross-check (series API) -------------------------------
    api: dict[str, float] = {}
    api_error = ""
    try:
        api = fetch_crosscheck(quarter)
    except AuditError as exc:
        api_error = str(exc)
    if api:
        vab_ok = "vab_api" in api and _rel_close(vab, api["vab_api"], SERIES_REL_TOL)
        rta_ok = "rta_api" in api and _rel_close(rta, api["rta_api"], SERIES_REL_TOL)
        check("api_vab", "VAB CSV == VAB serie API 323.1",
              fmt(api.get("vab_api", float("nan"))), fmt(vab), vab_ok)
        check("api_rta", "RTA CSV == RTA serie API 323.1",
              fmt(api.get("rta_api", float("nan"))), fmt(rta), rta_ok)
        rta_pct = rta / vab
        ebe_pct = ebe / vab
        rta_ok2 = "rta_pct_api" in api and _rel_close(rta_pct, api["rta_pct_api"], PCT_REL_TOL)
        ebe_ok2 = "ebe_pct_api" in api and _rel_close(ebe_pct, api["ebe_pct_api"], PCT_REL_TOL)
        check("api_rta_pct", "RTA/VAB calculado == serie 53.1 RTA_PCT",
              f"{api.get('rta_pct_api', float('nan')):.6f}", f"{rta_pct:.6f}", rta_ok2)
        check("api_ebe_pct", "EBE/VAB calculado == serie 53.1 EBE_PCT",
              f"{api.get('ebe_pct_api', float('nan')):.6f}", f"{ebe_pct:.6f}", ebe_ok2)
        bench_api = (api["ebe_pct_api"] / api["rta_pct_api"]
                     if api.get("rta_pct_api") else float("nan"))
        bench_ok = "ebe_pct_api" in api and "rta_pct_api" in api and _rel_close(
            ebe / rta, bench_api, BENCH_TOL)
        check("benchmark_ebe_rta", "EBE/RTA == EBE_PCT/RTA_PCT (series 53.1)",
              f"{bench_api:.6f}", f"{ebe / rta:.6f}", bench_ok)
        log.append(
            f"[3/6] CROSS-CHECK API :: VAB/RTA de la serie 323.1 y % del VAB (53.1), respuestas congeladas, coinciden "
            f"con el CSV — Δ rel ≤ {SERIES_REL_TOL:g} → OK"
        )
    else:
        for cid, label in (
            ("api_vab", "VAB CSV == VAB serie API 323.1"),
            ("api_rta", "RTA CSV == RTA serie API 323.1"),
            ("api_rta_pct", "RTA/VAB calculado == serie 53.1 RTA_PCT"),
            ("api_ebe_pct", "EBE/VAB calculado == serie 53.1 EBE_PCT"),
            ("benchmark_ebe_rta", "EBE/RTA == EBE_PCT/RTA_PCT (series 53.1)"),
        ):
            check(cid, label, "—", "—", False, warn=True, detail=api_error)
        log.append(f"[3/6] CROSS-CHECK API :: no disponible ({api_error}) — se marca WARN")

    # 3 — accounting closure --------------------------------------------------
    closure = rta + imb + otros_imp + ebe
    residual = vab - closure
    residual_pct = abs(residual) / abs(vab) * 100.0 if vab else float("inf")
    closure_ok = residual_pct <= IDENTITY_PCT_TOL
    check("identity_closure", f"VAB = RTA + IMB + OTROS_IMP + EBE ({quarter})",
          "residuo ≤ 0.01 %", f"{residual_pct:.6f} %", closure_ok)
    log.append(
        f"[4/6] CIERRE CONTABLE  :: VAB = RTA + IMB + OTROS_IMP + EBE → residuo "
        f"{fmt(residual)} M ARS ({residual_pct:.6f} %) {'OK' if closure_ok else 'FAIL'}"
    )

    # 4 — capa convencional (feedback de Pablo, paso 5) ------------------------
    # c, v, s y sus cocientes no se calculan: c no es el residuo del VAB (H3/H17), v no es RTA + α·IMB y
    # c + v + s = VAB era una tautología (H16). Se publican la cuenta convencional y referencias rotuladas.
    participacion_salarial = _ratio(rta, vab)
    participacion_ajustada = _ratio(rta + alpha * imb, vab)
    ebe_rta = _ratio(ebe, rta)
    log.append(
        f"[5/6] CUENTA CONVENCIONAL :: RTA/VAB = {_fmt4(participacion_salarial)} · "
        f"(RTA + {alpha:.2f}·IMB)/VAB = {_fmt4(participacion_ajustada)} (escenario α, no es capital variable) · "
        f"EBE/RTA = {_fmt4(ebe_rta)} (referencia bruta, no es s/v)"
    )
    log.append(
        "[6/6] CATEGORÍAS MARXISTAS :: c, v, s, s/v, c/v y p′ NO DISPONIBLES — requieren D1b–D6 "
        "(trabajo productivo, impuestos, consumo de capital fijo) y capital adelantado"
    )

    status = "ok" if all(ck["status"] != "fail" for ck in checks) else "fail"
    return {
        "engine": "audit",
        "script": "scripts/audit_2024q1.py",
        "quarter": quarter,
        "alpha": alpha,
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
            "vab": round(vab, 2),
            "rta": round(rta, 2),
            "imb": round(imb, 2),
            "otros_imp": round(otros_imp, 2),
            "ebe": round(ebe, 2),
            # No disponibles en el Hito A (nunca un número): ver log [6/6].
            "v": None,
            "s": None,
            "c": None,
            "s_v": None,
            "c_v": None,
            "p_prime": None,
            "ebe_rta": _round(ebe_rta, 4),
            "participacion_salarial": _round(participacion_salarial, 6),
            "participacion_ajustada_alpha": _round(participacion_ajustada, 6),
            # Residuo de la identidad de la CGI (VAB = RTA + IMB + OTROS_IMP + EBE), no de c + v + s.
            "identity_residual": round(residual, 6),
            "identity_pct": round(residual_pct, 8),
        },
        # Estado de cada métrica, para que la interfaz no lo infiera (C9): publicado = tal como lo
        # publica la CGI; calculado = cociente convencional; escenario = depende de alpha;
        # no_disponible = categoría marxista sin las decisiones que la definen.
        "estados": {
            **{k: "publicado" for k in ("vab", "rta", "imb", "otros_imp", "ebe")},
            "participacion_salarial": "calculado",
            "ebe_rta": "calculado",
            "participacion_ajustada_alpha": "escenario",
            **{k: "no_disponible" for k in ("c", "v", "s", "s_v", "c_v", "p_prime")},
        },
        "status": status,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="CGI-IMO quarter audit (c/v/s backtest)")
    parser.add_argument("--quarter", default="2024-Q1", help="quarter to audit (default 2024-Q1)")
    parser.add_argument("--alpha", type=float, default=0.5,
                        help="IMB share allocated to v, 0..1 (default 0.5)")
    args = parser.parse_args()

    quarter = args.quarter.strip().upper()
    parts = quarter.split("-")
    ok_quarter = (
        len(parts) == 2
        and parts[0].isdigit() and len(parts[0]) == 4
        and parts[1] in ("Q1", "Q2", "Q3", "Q4")
    )
    if not ok_quarter or not (0.0 <= args.alpha <= 1.0):
        _emit({
            "engine": "audit",
            "quarter": args.quarter,
            "status": "error",
            "log": [f"INVALID ARGUMENTS :: quarter={args.quarter!r} alpha={args.alpha}"],
            "checks": [],
            "metrics": {},
            "error": "invalid quarter (expected YYYY-Qn) or alpha outside [0, 1]",
        })
        return

    try:
        result = run_audit(quarter, args.alpha)
    except Exception as exc:  # noqa: BLE001 — always emit structured JSON on stdout
        _emit({
            "engine": "audit",
            "script": "scripts/audit_2024q1.py",
            "quarter": quarter,
            "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "status": "error",
            "log": [f"ERROR :: {exc}"],
            "checks": [],
            "metrics": {},
            "error": str(exc),
        })
        return

    _emit(result)


if __name__ == "__main__":
    main()
