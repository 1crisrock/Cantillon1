"""App B, «Cuentas marxistas» por período: la cuenta convencional que calcula el motor (python/cuenta) y el ejército de reserva.

c, v, s y sus cocientes no se calculan acá: por trimestre son «no disponible». La vista fiscal, solo si se pide, muestra flujos
reclasificados (python/fiscal_reclasificado.py). Este módulo promedia y rotula; no tiene fórmulas de la cuenta (C10).
"""
from __future__ import annotations

from . import data_loader
from . import fiscal_reclasificado

CGI_VARS = ("RTA", "EBE", "IMB", "VAB_pb", "OTROS_IMP")
CI_ROTULO = "base anual 2024 (VBP solo anual, INDEC)"
CI_TRIMESTRES = ("2024-Q1", "2024-Q2", "2024-Q3", "2024-Q4")


class MissingDataError(KeyError):
    """CGI-IMO input the account needs is missing (H1).

    `missing` lists every (variable, quarter) gap, sorted by quarter; it is empty
    when there are no quarters at all. `variable`/`quarter` are the first gap.
    """

    def __init__(self, missing: list[tuple[str, str]]):
        self.missing = missing
        self.variable, self.quarter = missing[0] if missing else (None, None)
        super().__init__(_describe_missing(missing))

    def __str__(self) -> str:
        return self.args[0]


def _describe_missing(missing: list[tuple[str, str]]) -> str:
    if not missing:
        return "CGI-IMO: no hay trimestres"
    by_var: dict[str, list[str]] = {}
    for variable, quarter in missing:
        by_var.setdefault(variable, []).append(quarter)
    parts = [f"falta {var} en {qs[0]}" if len(qs) == 1
             else f"falta {var} en {len(qs)} trimestres ({qs[0]} → {qs[-1]})"
             for var, qs in by_var.items()]
    return "CGI-IMO: " + "; ".join(parts)


def _check_complete(cgi_ts: dict[str, dict[str, float]]) -> None:
    """Raise MissingDataError listing every gap; no quarters at all is a gap too."""
    missing = [(var, q) for q in sorted(cgi_ts)
               for var in CGI_VARS if cgi_ts[q].get(var) is None]
    if missing or not cgi_ts:
        raise MissingDataError(missing)


# Fuentes de App B. Sin «auto» (H4, C7): la definición de la pantalla la elige quien la pide,
# nunca la disponibilidad de datos. Si la CGI no cubre el período, la cuenta sale no disponible.
SOURCES = ("cgi_imo", "fiscal")


def compute_all(period: str = "milei", mode: str = "nominal",
                ds: data_loader.DataSource | None = None,
                source: str = "cgi_imo") -> dict:
    if source not in SOURCES:
        raise ValueError(f"source debe ser una de {SOURCES} (no hay 'auto', H4): {source!r}")
    ds = ds or data_loader.DataSource()
    flows = ds.fiscal_flows(period, mode)
    series_rows = ds.timeseries(period, "nominal")

    if source == "cgi_imo":
        report = _compute_cgi_imo(period, mode, ds, series_rows)
    else:
        report = _compute_fiscal(period, mode, ds, flows, series_rows)
    report["warnings"] = [*ds.warnings, *report["warnings"]]
    return report


def _compute_fiscal(period, mode, ds, flows, series_rows):
    """Original fiscal-flow based computation."""
    decompositions = {lado: fiscal_reclasificado.agrupar(flows, lado) for lado in ("destination", "source")}
    dest = decompositions["destination"]
    warnings: list[dict] = []

    # EPH data: prefer real microdata over proxy index
    eph_data = None
    eph_quarterly = None
    try:
        eph_data = ds.eph_metrics(period)
        eph_quarterly = ds.eph_quarterly(period)
    except Exception as e:
        warnings.append(data_loader.error_warning("eph", e))

    if eph_quarterly:
        ra = reserve_army_eph(eph_quarterly)
    else:
        ra = reserve_army_series(series_rows)

    return {
        "period": period,
        "mode": mode,
        "source_mode": "fiscal",
        "cuenta": "flujos_fiscales_reclasificados",
        "decomposition": decompositions,
        "quarterly_nota": "no hay serie trimestral observada de los flujos fiscales",
        "reserve_army": ra,
        "eph": eph_data,
        "value_identity": {
            "c_plus_v_plus_s": round(dest["c"] + dest["v"] + dest["s"], 2),
            "sum_of_flows": round(sum(d["value"] for d in flows.get("destinations", [])), 2),
            "balanced": abs(dest["c"] + dest["v"] + dest["s"] - sum(
                d["value"] for d in flows.get("destinations", [])
            )) < 0.05,
        },
        # Los flujos fiscales redistribuyen valor ya producido: no son c, v, s (feedback de Pablo, objeción 2).
        "ratios": {
            k: {"value": None, "estado": "no_disponible", "formula": f,
                "requiere": "datos de producción; los flujos fiscales no son c, v, s"}
            for k, f in (("rate_of_surplus_value", "s' = s / v"), ("organic_composition", "q = c / v"),
                         ("rate_of_profit", "p' = s / (c + v)"))
        },
        "flow_labels": {
            "c": "fiscal flows grouped as «c» (reclassified — not constant capital)",
            "v": "fiscal flows grouped as «v» (reclassified — not variable capital)",
            "s": "fiscal flows grouped as «s» (reclassified — not surplus value)",
        },
        "warnings": warnings,
    }


# Feedback de Pablo (punto 3 y paso 5 de la especificación): mientras no estén construidos, c, v, s y los cocientes
# que dependen de ellos se muestran «no disponible». Lo que sí se publica es la capa convencional y sus referencias.
REQUISITOS_MARXISTAS = {
    "c": "consumo intermedio + desgaste del capital fijo (D4, D5)",
    "v": "RTA de trabajo productivo (D1b, D2, D6)",
    "s": "excedente de trabajo productivo sin duplicar impuestos ni CCF (D2, D3, D4, D5)",
    "rate_of_surplus_value": "s y v (Hito B)",
    "organic_composition": "c y v (Hito B)",
    "rate_of_profit": "s y capital adelantado: stock de capital y rotación (CT 4)",
}


def bloque_convencional(cgi_ts: dict[str, dict[str, float]], ci_2024: float | None) -> dict:
    """Capa convencional del período (sin interpretación marxista).

    Niveles = promedio de los trimestres (valores anualizados), nunca su suma (H2). La participación laboral ajustada no sale de acá:
    se calcula rama por rama y solo para 2024-T1 (fichas D1a y Q9).
    """
    _check_complete(cgi_ts)
    qs = sorted(cgi_ts)
    def media(k):
        return sum(cgi_ts[q][k] for q in qs) / len(qs)
    rta, imb, ebe, vab = media("RTA"), media("IMB"), media("EBE"), media("VAB_pb")
    filas = []
    for q in qs:
        r = cgi_ts[q]
        filas.append({"q": q, "rta": round(r["RTA"], 2), "imb": round(r["IMB"], 2), "ebe": round(r["EBE"], 2),
                      "oins": round(r["OTROS_IMP"], 2), "vab": round(r["VAB_pb"], 2),
                      "participacion_salarial": round(r["RTA"] / r["VAB_pb"], 4) if r["VAB_pb"] else None})
    return {
        "trimestres": len(qs),
        "base": "promedio de trimestres anualizados",
        "rta": round(rta, 2), "imb": round(imb, 2), "ebe": round(ebe, 2), "vab": round(vab, 2),
        "participacion_salarial": round(rta / vab, 4) if vab else None,
        "benchmark_ebe_rta": round(ebe / rta, 4) if rta else None,
        "ci_referencia_2024": None if ci_2024 is None else round(ci_2024, 2),
        "ci_rotulo": CI_ROTULO,
        "trimestral": filas,
    }


def _consumo_intermedio(cgi_ts: dict) -> float | None:
    """CI anual de 2024, del motor; solo si el período incluye los cuatro trimestres de ese año (ficha VBP)."""
    if not all(q in cgi_ts for q in CI_TRIMESTRES):
        return None
    from .cuenta import convencional
    return convencional.consumo_intermedio_2024()


def _compute_cgi_imo(period, mode, ds, series_rows):
    """La cuenta convencional del INDEC, calculada por el motor."""
    cgi_ts = ds.cgi_imo_ts(period)
    warnings: list[dict] = []
    convencional = None
    try:
        convencional = bloque_convencional(cgi_ts, _consumo_intermedio(cgi_ts))
    except MissingDataError as e:
        # Falta un dato -> no hay cuenta (None), nunca una rellena con ceros (H1)
        warnings.append({"fuente": "cgi_imo", "error": str(e),
                         "faltantes": [{"variable": var, "trimestre": q} for var, q in e.missing]})

    # Cobertura explícita (H4): cuántos trimestres del período trae la CGI. Nunca se cambia de fuente.
    trimestres_periodo = len(series_rows)
    if convencional and len(cgi_ts) < trimestres_periodo:
        warnings.append({"fuente": "cgi_imo", "aviso": "cobertura_parcial",
                         "trimestres_cgi": len(cgi_ts), "trimestres_periodo": trimestres_periodo})

    def _no_disponible(clave, formula):
        # Feedback de Pablo: no publicar cocientes sobre magnitudes no construidas (nunca un número).
        return {"value": None, "estado": "no_disponible", "formula": formula,
                "requiere": REQUISITOS_MARXISTAS[clave]}

    # EPH data: prefer real microdata over proxy index
    eph_data = None
    eph_quarterly = None
    try:
        eph_data = ds.eph_metrics(period)
        eph_quarterly = ds.eph_quarterly(period)
    except Exception as e:
        warnings.append(data_loader.error_warning("eph", e))

    if eph_quarterly:
        ra = reserve_army_eph(eph_quarterly)
    else:
        ra = reserve_army_series(series_rows)

    return {
        "period": period,
        "mode": mode,
        "source_mode": "cgi_imo",
        # c, v, s no se publican en el Hito A (feedback de Pablo, punto 3): nunca un número.
        "decomposition": {"destination": {"side": "cgi_imo", "c": None, "v": None, "s": None, "total": None,
                                          "estado": "no_disponible",
                                          "requiere": {k: REQUISITOS_MARXISTAS[k] for k in ("c", "v", "s")}}},
        "convencional": convencional,
        "convencional_nota": None if convencional else "CGI-IMO no disponible para el período (la serie empieza en 2016-T1, o faltan variables): la cuenta queda no disponible, sin pasar a flujos fiscales",
        "reserve_army": ra,
        "eph": eph_data,
        "ratios": {
            "rate_of_surplus_value": _no_disponible("rate_of_surplus_value", "s' = s / v"),
            "organic_composition": _no_disponible("organic_composition", "q = c / v"),
            "rate_of_profit": _no_disponible("rate_of_profit", "p' = s / (c + v), con capital adelantado"),
        },
        "flow_labels": {
            "c": "constant capital — not available (needs CI + fixed-capital consumption)",
            "v": "variable capital — not available (needs productive labor, D2)",
            "s": "surplus value — not available (needs D2–D5)",
        },
        "warnings": warnings,
    }


def reserve_army_series(rows: list[dict]) -> list[dict]:
    """Custom index of the relative surplus population (industrial reserve army).

    Marx's reserve army swells when labor is (a) displaced by a rising organic
    composition and (b) cheapened relative to its reproduction cost. We proxy the
    pressure with observable indexes, normalized to 100 at the series start:

      wage-pressure  pw = wage_peak / wage       (real wage below its peak)
      slack-pressure pg = gdp_peak / gdp         (activity below its peak)
      inflation-lag  pi = 1 + cpi/100            (wage lag vs prices)

      index = 100 * (pw^0.6 * pg^0.25 * pi^0.15) / baseline
    """
    if not rows:
        return []
    wages = [float(r.get("wage") or 0.0) for r in rows]
    gdps = [float(r.get("gdp") or 0.0) for r in rows]
    wage_peak = max(wages) or 1.0
    gdp_peak = max(gdps) or 1.0

    baseline = None
    out: list[dict] = []
    for r in rows:
        pw = wage_peak / max(float(r.get("wage") or 0.01), 0.01)
        pg = gdp_peak / max(float(r.get("gdp") or 0.01), 0.01)
        pi = 1.0 + (float(r.get("cpi") or 0.0)) / 100.0
        raw = (pw ** 0.6) * (pg ** 0.25) * (pi ** 0.15)
        if baseline is None:
            baseline = raw
        out.append({"q": r.get("q"), "value": round(raw / baseline * 100.0, 1)})
    return out


def reserve_army_eph(eph_quarterly: list[dict]) -> list[dict]:
    """Índice del ejército de reserva desde la EPH: EIR / PEA, 100 = primer trimestre con dato.

    Sin rellenos (regla 3): un trimestre sin `eir_sobre_pea` queda con valor None, nunca 0, y no se
    reemplaza por la tasa de desempleo (es otra variable). Si ningún trimestre trae el dato, no hay índice.
    """
    if not eph_quarterly:
        return []
    values = [row.get("eir_sobre_pea") for row in eph_quarterly]
    baseline = next((v for v in values if v not in (None, 0)), None)
    if baseline is None:
        return []
    campos = ("eir_sobre_pea", "tasa_desempleo", "tasa_informalidad",
              "eir_total", "eir_flotante", "eir_latente", "eir_estancado")
    out = []
    for row, v in zip(eph_quarterly, values):
        out.append({
            "q": row["q"],
            "value": None if v is None else round((v / baseline) * 100.0, 1),
            "eph_raw": {k: row.get(k) for k in campos},
        })
    return out


if __name__ == "__main__":
    for period in ("kirchner", "macri", "fernandez", "milei"):
        for source in SOURCES:
            report = compute_all(period, "nominal", source=source)
            conv = report.get("convencional") or {}
            print(f"[{period.upper():9s}] src={report['source_mode']:7s} "
                  f"RTA/VAB={conv.get('participacion_salarial')} warnings={len(report['warnings'])}")
