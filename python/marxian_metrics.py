"""App B metric engine — Marxian value categories over the fiscal flows.

Maps every fiscal source/destination to a value category:

  c — constant capital (means of production): energy & transport subsidies
  v — variable capital (reproduction of labor power): pensions, wages, health/education
  s — surplus value (captured above reproduction): debt interest, finance,
      quasi-fiscal, income/consumption/financial taxes, state apparatus

Classic ratios (Marx, Das Kapital I, ch. 9-13):

  rate of surplus value  s' = s / v          (exploitation rate)
  organic composition    q  = c / v          (OCC)
  rate of profit         p' = s / (c + v)    (profitability of total capital)

The category mapping is interpretive by design and fully configurable — pass
custom source/destination maps to override the defaults.
"""
from __future__ import annotations

from . import data_loader
from . import produccion

CATEGORIES = ("c", "v", "s")

# Destination (distribution) side — where extracted value is spent
DESTINATION_CATEGORIES: dict[str, str] = {
    "ANSES (Pensions)": "v",
    "Public Wages": "v",
    "Health & Education": "v",
    "Energy Subsidies": "c",
    "Transport Subsidies": "c",
    "Provinces": "s",
    "Debt Interest": "s",
    "BCRA Quasi-Fiscal": "s",
    "Other Ministries": "s",
}

# Source (extraction) side — which value category each levy drains
SOURCE_CATEGORIES: dict[str, str] = {
    "Social Security": "v",        # payroll levy on the wage fund
    "IVA (VAT)": "s",              # consumption tax on wage spend -> surplus
    "Income Tax": "s",
    "Export Duties": "s",          # extraction from Dept I surplus
    "Debits & Credits": "s",       # financial turnover tax
    "Inflation Tax": "s",
    "Debt Issuance": "s",          # fictitious capital claim on future surplus
    "Fuel Tax": "s",
    "Other Taxes": "s",
    "PAIS Tax": "s",
}


def _classify(items: list[dict], mapping: dict[str, str]) -> tuple[dict[str, float], list[str]]:
    totals = {k: 0.0 for k in CATEGORIES}
    unclassified: list[str] = []
    for item in items:
        cat = mapping.get(item["name"])
        if cat in CATEGORIES:
            totals[cat] += item["value"]
        else:
            unclassified.append(item["name"])
    return totals, unclassified


def decompose(flows: dict, side: str = "destination",
              source_map: dict[str, str] | None = None,
              dest_map: dict[str, str] | None = None) -> dict:
    """Decompose fiscal flows into c / v / s on the chosen side.

    side="destination": the distribution side (where extracted value is spent).
    side="source":      the extraction side (which value category each levy hits).
    """
    mapping = dest_map or DESTINATION_CATEGORIES
    items = flows.get("destinations", [])
    if side == "source":
        mapping = source_map or SOURCE_CATEGORIES
        items = flows.get("sources", [])
    totals, unclassified = _classify(items, mapping)
    total = totals["c"] + totals["v"] + totals["s"]
    return {
        "side": side,
        "c": round(totals["c"], 2),
        "v": round(totals["v"], 2),
        "s": round(totals["s"], 2),
        "total": round(total, 2),
        "unclassified": unclassified,
    }


def rate_of_surplus_value(flows: dict, side: str = "destination", **maps) -> dict:
    """s' = s / v — exploitation rate. None when v == 0."""
    d = decompose(flows, side, **maps)
    return {
        "value": round(d["s"] / d["v"], 3) if d["v"] else None,
        "formula": "s' = s / v",
        **d,
    }


def organic_composition(flows: dict, side: str = "destination", **maps) -> dict:
    """q = c / v — organic composition of capital. None when v == 0."""
    d = decompose(flows, side, **maps)
    return {
        "value": round(d["c"] / d["v"], 3) if d["v"] else None,
        "formula": "q = c / v",
        **d,
    }


def rate_of_profit(flows: dict, side: str = "destination", **maps) -> dict:
    """p' = s / (c + v) — profitability of total capital."""
    d = decompose(flows, side, **maps)
    return {
        "value": round(d["s"] / (d["c"] + d["v"]), 3) if (d["c"] + d["v"]) else None,
        "formula": "p' = s / (c + v)",
        **d,
    }


# --------------------------------------------------------------------------- #
# CGI-IMO decomposition — INDEC national accounts as primary source
# --------------------------------------------------------------------------- #
CGI_IMO_DECOMPOSITION_VARS = ("RTA", "EBE", "IMB", "VAB_pb")


class MissingDataError(KeyError):
    """CGI-IMO input the decomposition needs is missing (H1).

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
               for var in CGI_IMO_DECOMPOSITION_VARS if cgi_ts[q].get(var) is None]
    if missing or not cgi_ts:
        raise MissingDataError(missing)


def decompose_cgi_imo(cgi_ts: dict[str, dict[str, float]],
                      imb_alpha: float = 0.5) -> dict:
    """Decompose using INDEC CGI-IMO data as the primary value source.

    v = RTA + α × IMB     (variable capital: wages + proportional mixed income)
    s = EBE + (1-α) × IMB (surplus value: operating surplus + proportional mixed income)
    c = VAB − v − s       (residuo: solo los impuestos netos a la actividad; NO es capital
                           constante. _compute_cgi_imo lo reemplaza por CI anual, ver bloque_anual_cgi)

    imb_alpha: share of IMB allocated to v (0.0–1.0, default 0.5).
    """
    _check_complete(cgi_ts)
    total_rta = 0.0
    total_ebe = 0.0
    total_imb = 0.0
    total_vab = 0.0
    quarters = sorted(cgi_ts.keys())
    for q in quarters:
        row = cgi_ts[q]
        total_rta += row["RTA"]
        total_ebe += row["EBE"]
        total_imb += row["IMB"]
        total_vab += row["VAB_pb"]

    v = total_rta + imb_alpha * total_imb
    s = total_ebe + (1 - imb_alpha) * total_imb
    c = total_vab - v - s  # residual
    total = total_vab

    return {
        "side": "cgi_imo",
        "c": round(c, 2),
        "v": round(v, 2),
        "s": round(s, 2),
        "total": round(total, 2),
        "imComponents": {
            "rta": round(total_rta, 2),
            "ebe": round(total_ebe, 2),
            "imb": round(total_imb, 2),
            "vab": round(total_vab, 2),
            "imb_alpha": imb_alpha,
        },
        "unclassified": [],
    }


def decompose_cgi_imo_quarterly(cgi_ts: dict[str, dict[str, float]],
                                 imb_alpha: float = 0.5) -> list[dict]:
    """Quarterly path using CGI-IMO RTA/EBE/IMB directly per quarter.

    Unlike the fiscal mode which models quarterly shares from GDP/wage indexes,
    CGI-IMO provides actual quarterly national-accounts values.
    """
    _check_complete(cgi_ts)
    out: list[dict] = []
    for q in sorted(cgi_ts.keys()):
        row = cgi_ts[q]
        rta = row["RTA"]
        ebe = row["EBE"]
        imb = row["IMB"]
        vab = row["VAB_pb"]

        v = rta + imb_alpha * imb
        s = ebe + (1 - imb_alpha) * imb
        t = vab

        # c no se calcula por trimestre: el VBP solo es anual (ficha VBP, regla 5).
        # Antes c = VAB − v − s, que es solo el residuo de impuestos netos (≈ −1 % del VAB).
        out.append({
            "q": q,
            "c": None,
            "v": round(v, 2),
            "s": round(s, 2),
            "total": round(t, 2),
            "c_v": None,
            "s_v": round(s / v, 3) if v else None,
            "p_prime": None,
        })
    return out


BLOQUE_ANUAL_VARS = (*CGI_IMO_DECOMPOSITION_VARS, "OTROS_IMP")
VAB_REL_TOL = 1e-6  # VAB anual 2024: xls (Cuadro 4 «Total») vs promedio CGI trimestral


def bloque_anual_cgi(cgi_ts: dict[str, dict[str, float]], imb_alpha: float = 0.5,
                     year: int = produccion.ANIO_BASE, prod: dict | None = None) -> dict:
    """c, v, s del año base en una misma frecuencia anual.

    c = CI = VBP − VAB (capital constante circulante, ficha VBP).
    v y s = promedio de los cuatro trimestres CGI (los valores trimestrales están
    anualizados, así que el promedio es el valor anual, igual que el «Total» del xls).

    Devuelve {"disponible": False, "motivo": ...} si falta algún trimestre o alguna variable
    (RTA, EBE, IMB, VAB_pb, OTROS_IMP) en alguno, si no está
    el xls congelado o si el VAB anual de ambas fuentes no coincide (misma versión).
    """
    qs = [f"{year}-Q{i}" for i in range(1, 5)]
    if not all(q in cgi_ts for q in qs):
        return {"disponible": False, "motivo": f"el período no incluye los cuatro trimestres de {year}"}
    try:
        prod = prod or produccion.produccion_anual(year)
    except produccion.ProduccionNoDisponible as exc:
        return {"disponible": False, "motivo": str(exc)}

    # Regla 3 (Hito A): ninguna variable faltante entra como 0. OTROS_IMP no está en
    # CGI_IMO_DECOMPOSITION_VARS (la descomposición no lo usa), pero el cierre del VAB sí.
    faltantes = [(var, q) for q in qs for var in BLOQUE_ANUAL_VARS if cgi_ts[q].get(var) is None]
    if faltantes:
        return {"disponible": False,
                "motivo": f"faltan datos CGI de {year}: " + ", ".join(f"{v} {q}" for v, q in faltantes),
                "faltantes": [{"variable": v, "trimestre": q} for v, q in faltantes]}

    def mean(key):
        return sum(cgi_ts[q][key] for q in qs) / 4.0

    rta, ebe, imb, vab, oins = mean("RTA"), mean("EBE"), mean("IMB"), mean("VAB_pb"), mean("OTROS_IMP")
    if not prod["VAB"] or abs(vab - prod["VAB"]) / abs(prod["VAB"]) > VAB_REL_TOL:
        return {"disponible": False,
                "motivo": f"VAB {year} no coincide entre CGI ({vab:,.0f}) y el xls ({prod['VAB']:,.0f})"}

    v = rta + imb_alpha * imb
    s = ebe + (1 - imb_alpha) * imb
    c = prod["CI"]
    return {
        "disponible": True,
        "side": "cgi_imo",
        "base": produccion.ROTULO,
        "year": year,
        "estado_datos": prod["estado"],
        "c": round(c, 2),
        "v": round(v, 2),
        "s": round(s, 2),
        "total": round(prod["VBP"], 2),
        "imComponents": {
            "vbp": round(prod["VBP"], 2),
            "ci": round(c, 2),
            "vab": round(vab, 2),
            "rta": round(rta, 2),
            "ebe": round(ebe, 2),
            "imb": round(imb, 2),
            "otros_imp": round(oins, 2),
            "imb_alpha": imb_alpha,
        },
        "fuente": prod["fuente"],
        "unclassified": [],
    }


# Fuentes de App B. Sin «auto» (H4, C7): la definición de la pantalla la elige quien la pide,
# nunca la disponibilidad de datos. Si la CGI no cubre el período, la cuenta sale no disponible.
SOURCES = ("cgi_imo", "fiscal")


def compute_all(period: str = "milei", mode: str = "nominal",
                ds: data_loader.DataSource | None = None,
                source: str = "cgi_imo", imb_alpha: float = 0.5) -> dict:
    if source not in SOURCES:
        raise ValueError(f"source debe ser una de {SOURCES} (no hay 'auto', H4): {source!r}")
    ds = ds or data_loader.DataSource()
    flows = ds.fiscal_flows(period, mode)
    series_rows = ds.timeseries(period, "nominal")

    if source == "cgi_imo":
        report = _compute_cgi_imo(period, mode, ds, flows, series_rows, imb_alpha)
    else:
        report = _compute_fiscal(period, mode, ds, flows, series_rows)
    report["warnings"] = [*ds.warnings, *report["warnings"]]
    return report


def _compute_fiscal(period, mode, ds, flows, series_rows):
    """Original fiscal-flow based computation."""
    decompositions = {"destination": decompose(flows, "destination"), "source": decompose(flows, "source")}
    dest = decompositions["destination"]
    warnings: list[dict] = []

    # CGI-IMO overlay: fetch INDEC data when available
    cgi_imo = None
    try:
        cgi_imo = ds.cgi_imo_totals()
    except Exception as e:
        warnings.append(data_loader.error_warning("cgi_imo", e))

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
        # La serie trimestral modelada (interpolación por índices) no se muestra: no es un dato observado
        # (H6; feedback de Pablo, objeción 4). Q11 decide si se elimina o se rotula «ilustrativa».
        "quarterly": [],
        "quarterly_nota": "serie trimestral modelada oculta: no es un dato observado (H6, Q11)",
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
        "cgi_imo": cgi_imo,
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


def bloque_convencional(cgi_ts: dict[str, dict[str, float]], imb_alpha: float,
                        anual: dict) -> dict:
    """Capa convencional del período (sin interpretación marxista).

    Niveles = promedio de los trimestres (valores anualizados), nunca su suma (H2).
    Requiere que la CGI esté completa (lo verifica antes `_check_complete`).
    """
    qs = sorted(cgi_ts)
    def media(k):
        return sum(cgi_ts[q][k] for q in qs) / len(qs)
    rta, imb, ebe, vab = media("RTA"), media("IMB"), media("EBE"), media("VAB_pb")
    filas = []
    for q in qs:
        r = cgi_ts[q]
        filas.append({"q": q, "rta": round(r["RTA"], 2), "imb": round(r["IMB"], 2), "ebe": round(r["EBE"], 2),
                      "oins": round(r["OTROS_IMP"], 2) if r.get("OTROS_IMP") is not None else None,
                      "vab": round(r["VAB_pb"], 2),
                      "participacion_salarial": round(r["RTA"] / r["VAB_pb"], 4) if r["VAB_pb"] else None})
    return {
        "trimestres": len(qs),
        "base": "promedio de trimestres anualizados",
        "rta": round(rta, 2), "imb": round(imb, 2), "ebe": round(ebe, 2), "vab": round(vab, 2),
        "participacion_salarial": round(rta / vab, 4) if vab else None,
        "participacion_laboral_ajustada_alpha": round((rta + imb_alpha * imb) / vab, 4) if vab else None,
        "alpha": imb_alpha,
        "benchmark_ebe_rta": round(ebe / rta, 4) if rta else None,
        "ci_referencia_2024": anual.get("c") if anual.get("disponible") else None,
        "ci_rotulo": produccion.ROTULO,
        "trimestral": filas,
    }


def _compute_cgi_imo(period, mode, ds, flows, series_rows, imb_alpha):
    """CGI-IMO national accounts as primary value source."""
    cgi_ts = ds.cgi_imo_ts(period)
    warnings: list[dict] = []
    try:
        quarterly = decompose_cgi_imo_quarterly(cgi_ts, imb_alpha)
        base = decompose_cgi_imo(cgi_ts, imb_alpha)  # valida que no falten datos (C2.2)
        complete = True
    except MissingDataError as e:
        # Missing input -> no decomposition (None), never a zero-filled one
        warnings.append({"fuente": "cgi_imo", "error": str(e),
                         "faltantes": [{"variable": var, "trimestre": q} for var, q in e.missing]})
        base = {"side": "cgi_imo", "c": None, "v": None, "s": None, "total": None,
                "imComponents": None, "unclassified": []}
        quarterly = []
        complete = False

    # Cobertura explícita (H4): cuántos trimestres del período trae la CGI. Nunca se cambia de fuente.
    trimestres_periodo = len(series_rows)
    if complete and len(cgi_ts) < trimestres_periodo:
        warnings.append({"fuente": "cgi_imo", "aviso": "cobertura_parcial",
                         "trimestres_cgi": len(cgi_ts), "trimestres_periodo": trimestres_periodo})

    if complete:
        anual = bloque_anual_cgi(cgi_ts, imb_alpha)
    else:
        anual = {"disponible": False, "motivo": "datos CGI incompletos"}

    if anual["disponible"]:
        # c, v y s en la misma base anual 2024: es la única forma de tener c (ficha VBP).
        dec = {k: v for k, v in anual.items() if k != "disponible"}
    else:
        # Sin capa de producción, c queda no disponible (antes: residuo del VAB).
        dec = base
        dec["c"] = None
        dec["c_no_disponible"] = anual["motivo"]

    convencional = bloque_convencional(cgi_ts, imb_alpha, anual) if complete else None

    def _no_disponible(clave, formula):
        # Feedback de Pablo: no publicar cocientes sobre magnitudes no construidas (nunca un número).
        return {"value": None, "estado": "no_disponible", "formula": formula,
                "requiere": REQUISITOS_MARXISTAS[clave]}

    # Solo con el bloque anual hay componentes completos para las identidades.
    comp = dec["imComponents"] if anual["disponible"] else None
    vab_closure = (comp["vab"] - (comp["rta"] + comp["ebe"] + comp["imb"] + comp["otros_imp"])
                   if comp else None)

    # CGI-IMO overlay for KPIs
    cgi_imo_totals = None
    try:
        cgi_imo_totals = ds.cgi_imo_totals()
    except Exception as e:
        warnings.append(data_loader.error_warning("cgi_imo", e))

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
                                          "requiere": {k: REQUISITOS_MARXISTAS[k] for k in ("c", "v", "s")},
                                          "unclassified": []}},
        "convencional": convencional,
        "convencional_nota": None if complete else "CGI-IMO no disponible para el período (la serie empieza en 2016-T1, o faltan variables): la cuenta queda no disponible, sin pasar a flujos fiscales",
        "quarterly": [],
        "reserve_army": ra,
        "eph": eph_data,
        "value_identity": (
            {
                # VBP = CI + VAB y VAB = RTA + EBE + IMB + OINS (cierre de la CGI)
                "vbp_minus_ci_minus_vab": round(comp["vbp"] - comp["ci"] - comp["vab"], 2),
                "vab_closure_residual": round(vab_closure, 2),
                "balanced": abs(comp["vbp"] - comp["ci"] - comp["vab"]) < 1.0 and abs(vab_closure) < 1.0,
            }
            if anual["disponible"] else
            {"c_plus_v_plus_s": None,
             "sum_of_flows": round(dec["total"], 2) if complete else None,
             "balanced": None,
             "nota": "c no disponible: " + anual["motivo"]}
        ),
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
        "cgi_imo": cgi_imo_totals,
        "warnings": warnings,
    }


def quarterly_decomposition(flows: dict, rows: list[dict]) -> list[dict]:
    """Model the period's c/v/s fiscal decomposition across quarters.

    Fiscal flows are a per-period snapshot, so the quarterly path is modeled
    transparently: each quarter receives a share of the period's real totals,
    with the *shape* driven by observable macro indexes from the quarterly series

      c  ∝ real GDP index (activity -> means-of-production flows)
      v  ∝ real wage index (reproduction of labor power)
      s  = total - c - v  (residual surplus capture)

    Period totals (C, V, S) are preserved exactly. Ratio series (c/v, s/v, p')
    therefore evolve quarter to quarter while staying anchored to the fiscal data.
    """
    d = decompose(flows, "destination")
    C, V, S = d["c"], d["v"], d["s"]
    T = C + V + S
    gs = [float(r.get("gdp") or 0.0) for r in rows]
    ws = [float(r.get("wage") or 0.0) for r in rows]
    gsum = sum(gs) or 1.0
    wsum = sum(ws) or 1.0
    c_shares = [C * g / gsum for g in gs]
    v_shares = [V * w / wsum for w in ws]
    t_shares = [T * g / gsum for g in gs]

    out: list[dict] = []
    for i, r in enumerate(rows):
        c, v, t = c_shares[i], v_shares[i], t_shares[i]
        s = t - c - v
        out.append({
            "q": r.get("q"),
            "c": round(c, 2),
            "v": round(v, 2),
            "s": round(s, 2),
            "total": round(t, 2),
            "c_v": round(c / v, 3) if v else None,
            "s_v": round(s / v, 3) if v else None,
            "p_prime": round(s / (c + v), 3) if (c + v) else None,
        })
    return out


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
    """Build reserve army index from real EPH microdata.

    Uses the EIR (Ejército Industrial de Reserva) / PEA ratio as the primary
    indicator, normalized to 100 at the series start. Falls back to
    unemployment rate when EIR is unavailable.

    Each row in eph_quarterly should have:
      q, eir_sobre_pea (or tasa_desempleo as fallback), eir_total
    """
    if not eph_quarterly:
        return []
    # Prefer EIR/PEA ratio; fall back to unemployment rate
    values = []
    for row in eph_quarterly:
        v = row.get("eir_sobre_pea") or row.get("tasa_desempleo") or 0.0
        values.append(v)

    baseline = values[0] if values else 1.0
    if baseline == 0:
        baseline = 1.0

    out = []
    for i, row in enumerate(eph_quarterly):
        idx = round((values[i] / baseline) * 100.0, 1) if baseline else 0.0
        out.append({
            "q": row["q"],
            "value": idx,
            "eph_raw": {
                "eir_sobre_pea": row.get("eir_sobre_pea", 0),
                "tasa_desempleo": row.get("tasa_desempleo", 0),
                "tasa_informalidad": row.get("tasa_informalidad", 0),
                "eir_total": row.get("eir_total", 0),
                "eir_flotante": row.get("eir_flotante", 0),
                "eir_latente": row.get("eir_latente", 0),
                "eir_estancado": row.get("eir_estancado", 0),
            },
        })
    return out


if __name__ == "__main__":
    for period in ("kirchner", "macri", "fernandez", "milei"):
        for source in SOURCES:
            report = compute_all(period, "nominal", source=source)
            conv = report.get("convencional") or {}
            print(f"[{period.upper():9s}] src={report['source_mode']:7s} "
                  f"RTA/VAB={conv.get('participacion_salarial')} warnings={len(report['warnings'])}")
