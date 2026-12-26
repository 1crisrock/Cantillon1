"""Payload shaping — converts engine reports into UI-ready JSON:

  * charts — chronological data arrays / Plotly-style traces
  * kpis   — Bloomberg-style KPI grid (value, unit, tone, formula, band)
  * sankey — matrix + node/link maps for Sankey flow diagrams

Each builder returns {"charts": {...}, "kpis": [...], "sankey": {...}} and the
CLI bridge (serve.py) wraps them with engine/period/mode metadata.
"""
from __future__ import annotations

from .marxian_metrics import SOURCE_CATEGORIES
from .reproduction_metrics import GROUP_NAMES
from .participaciones import participaciones
from . import data_loader

TONE_GREEN = "positive"
TONE_AMBER = "warning"
TONE_RED = "critical"
TONE_NEUTRAL = "neutral"


# Estados de un indicador que la UI sabrá pintar (C9). Sin estado = dato o cálculo corriente.
ESTADOS_KPI = {"ok", "no_disponible", "pendiente", "bloqueado", "parcial", "escenario"}


def kpi(key, label, value, unit="", tone=TONE_NEUTRAL, formula=None, band=None, note=None,
        status=None, requires=None, coverage=None):
    """Tarjeta de la UI. `status`, `requires` y `coverage` son opcionales (C7) y solo aparecen si se dan."""
    if isinstance(value, float):
        value = round(value, 2)
    if status is not None and status not in ESTADOS_KPI:
        raise ValueError(f"status de KPI desconocido: {status!r}")
    if status == "no_disponible" and value not in (None, "Not available"):
        raise ValueError(f"{key}: un indicador no_disponible no lleva valor (regla 2)")
    out = {
        "key": key,
        "label": label,
        "value": value,
        "unit": unit,
        "tone": tone,
        "band": band,
        "formula": formula,
        "note": note,
    }
    if status is not None:
        out["status"] = status
    if requires is not None:
        out["requires"] = requires
    if coverage is not None:
        out["coverage"] = coverage
    return out


def _pressure_tone(score: float) -> str:
    if score >= 75:
        return TONE_RED
    if score >= 25:
        return TONE_AMBER
    return TONE_GREEN


def _mdr_tone(value: float) -> str:
    if value > 1.5:
        return TONE_RED
    if value > 1.0:
        return TONE_AMBER
    return TONE_GREEN


def _scatter(name, x, y, unit=""):
    return {"name": name, "type": "scatter", "x": x, "y": y, "unit": unit}


def _bar(name, labels, values, unit=""):
    return {"name": name, "type": "bar", "x": labels, "y": values, "unit": unit}


# --------------------------------------------------------------------------- #
# App A — CMPI / FPI
# --------------------------------------------------------------------------- #
def build_app_a(period, mode, report, series, flows):
    md = report["monetary_dilution"]
    cv = report["cantillon_vector"]
    fc = report["fiscal_capture"]
    cmpi = report["cmpi"]
    fpi = report["fpi"]
    quarters = [d["q"] for d in series]
    mdr_series = md["series"]

    charts = {
        "x": quarters,
        "traces": [
            _scatter("MDR", [d["q"] for d in mdr_series], [d["value"] for d in mdr_series], "x"),
            _scatter("CMPI (0-100)", [d["q"] for d in report["cmpi_series"]],
                     [d["score"] for d in report["cmpi_series"]], "score"),
            _scatter("CPI YoY", quarters, [d["cpi"] for d in series], "%"),
            _scatter("Monetary Base (MB)", quarters, [d["mb"] for d in series], "T ARS"),
            _scatter("Remunerated Liab (RL)", quarters, [d["rl"] for d in series], "T ARS"),
        ],
        "layout_hint": {
            "title": f"Cantillon Monetary Pressure — {period}",
            "xaxis": "Quarter", "yaxis": "value",
        },
    }

    kpis = [
        kpi("mdr", "Monetary Dilution Ratio", md["current"], "x",
            _mdr_tone(md["current"]), "RL / MB"),
        kpi("mdr_peak", "MDR Peak", md["peak"], "x", TONE_AMBER),
        kpi("mdr_delta", "MDR Change", md["delta_pct"], "%",
            TONE_RED if md["delta_pct"] > 0 else TONE_GREEN),
        kpi("cantillon_gap", "Cantillon Gap", cv["cantillon_gap"], "pp",
            TONE_RED if cv["cantillon_gap"] > 30 else TONE_AMBER if cv["cantillon_gap"] > 10 else TONE_GREEN,
            "Assets vs Real Wages"),
        kpi("bs_growth", "Balance-Sheet Growth", cv["balance_sheet_growth"], "%"),
        kpi("asset_growth", "Equities (USD) Growth", cv["asset_growth"], "%"),
        kpi("wage_growth", "Real Wage Growth", cv["wage_growth"], "%"),
        kpi("fcr", "Fiscal Capture Ratio", fc["ratio"], "%",
            TONE_AMBER if fc["ratio"] > 0.15 else TONE_GREEN,
            "(Energy + Transport Subsidies) / Total Extraction"),
        kpi("inflation_tax_share", "Inflation-Tax Share", fc["inflation_tax_share"], "%", TONE_AMBER),
        kpi("cmpi", "CMPI", cmpi["score"], "0-100", _pressure_tone(cmpi["score"]),
            cmpi["formula"], cmpi["band"]),
        kpi("fpi", "FPI", fpi["score"], "0-100", _pressure_tone(fpi["score"]),
            fpi["formula"], fpi["band"]),
    ]

    source_idx = {s["name"]: i for i, s in enumerate(flows["sources"])}
    dest_offset = len(flows["sources"])
    dest_idx = {d["name"]: dest_offset + i for i, d in enumerate(flows["destinations"])}
    sankey = {
        "nodes": [
            {"name": s["name"], "category": s["category"], "side": "source"} for s in flows["sources"]
        ] + [
            {"name": d["name"], "category": d["category"], "side": "destination"}
            for d in flows["destinations"]
        ],
        "links": [
            {
                "source": source_idx[l["source"]],
                "target": dest_idx[l["target"]],
                "source_name": l["source"],
                "target_name": l["target"],
                "value": l["value"],
            }
            for l in flows["links"]
        ],
        "matrix": None,
    }

    return {"charts": charts, "kpis": kpis, "sankey": sankey, "raw": report}


# --------------------------------------------------------------------------- #
# App B — Marxian value decomposition
# --------------------------------------------------------------------------- #
def build_app_b(period, mode, report, flows, real_term=100, imb_alpha=0.5):
    dec = report["decomposition"]["destination"]
    ratios = report["ratios"]
    srv, occ, rop = ratios["rate_of_surplus_value"], ratios["organic_composition"], ratios["rate_of_profit"]
    quarterly = report.get("quarterly", [])
    reserve_army = report.get("reserve_army", [])
    quarters = [r["q"] for r in quarterly]
    source_mode = report.get("source_mode", "fiscal")
    flow_labels = report.get("flow_labels", {})

    # Real-term blend: 100% -> constant-2024 USD (B USD), 0% -> real ARS (T).
    # Ratios are scale-invariant; this only rescales levels (decomposition, bars).
    if source_mode == "cgi_imo":
        # CGI-IMO values are in M ARS; scale to B ARS for display
        scale = 1.0 / 1000.0  # M ARS → B ARS
        # Sin conversión a dólares: USD_FACTOR es de T ARS a B USD y acá daba montos 1000 veces más grandes. Además
        # es un tipo de cambio fijo, que no sirve para pesos corrientes de trimestres distintos. Falta decidir cuál usar.
        unit = "B ARS (INDEC)"
    elif mode == "usd":
        scale = 1.0 + (data_loader.USD_FACTOR - 1.0) * (real_term / 100.0)
        unit = "B USD" if real_term >= 100 else f"B USD (RT {real_term:.0f}%)"
    else:
        scale, unit = 1.0, "T ARS (2024 real)"

    # Feedback de Pablo (punto 3, paso 5): c, v, s y sus cocientes no se publican en el Hito A.
    # En modo fiscal los niveles son grupos de flujos fiscales reclasificados, no categorías de valor.
    c, v, s = (None if dec.get(k) is None else round(dec[k] * scale, 2) for k in ("c", "v", "s"))
    labels = ["c (fiscal group)", "v (fiscal group)", "s (fiscal group)"]
    values = [c, v, s]
    conv = report.get("convencional")
    # Cobertura de la CGI dentro del período elegido (H4): se muestra, nunca se oculta.
    cobertura = next((w for w in report.get("warnings") or [] if w.get("aviso") == "cobertura_parcial"), None)

    traces = []
    if source_mode != "cgi_imo" and c is not None:
        traces = [_bar("Fiscal flows reclassified (not c, v, s)", labels, values, unit)]
    if conv:
        filas = conv["trimestral"]
        traces.append(_scatter("Wage share (RTA / VAB)", [r["q"] for r in filas],
                               [r["participacion_salarial"] for r in filas], "share"))
    traces.append(_scatter("Reserve Army Index", [x["q"] for x in reserve_army], [x["value"] for x in reserve_army], "idx"))
    charts = {
        "x": [r["q"] for r in conv["trimestral"]] if conv else labels,
        "traces": traces,
        "layout_hint": {"title": f"Conventional account (INDEC CGI) — {period}" if conv
                        else f"Fiscal flows reclassified — {period}", "xaxis": "Quarter"},
    }

    ra_latest = reserve_army[-1]["value"] if reserve_army else None
    ra_es_eph = bool(report.get("eph")) and bool((report.get("eph") or {}).get("quarter_count"))
    na = "Not available"
    kpis = [
        kpi("rate_of_surplus_value", "Rate of Surplus Value (s')", na, "", TONE_NEUTRAL,
            f"{srv['formula']} · requires {srv.get('requiere', 'Hito B')}",
            status="no_disponible", requires=srv.get("requiere", "Hito B")),
        kpi("organic_composition", "Organic Composition (c/v)", na, "", TONE_NEUTRAL,
            f"{occ['formula']} · requires {occ.get('requiere', 'Hito B')}",
            status="no_disponible", requires=occ.get("requiere", "Hito B")),
        kpi("rate_of_profit", "Rate of Profit (p')", na, "", TONE_NEUTRAL,
            f"{rop['formula']} · requires {rop.get('requiere', 'Hito B')}",
            status="no_disponible", requires=rop.get("requiere", "Hito B")),
        kpi("reserve_army",
            "EIR index (EPH, first quarter = 100)" if ra_es_eph else "Reserve Army proxy index (wage/GDP/CPI — not EPH)",
            ra_latest, "idx", TONE_NEUTRAL,
            "EIR / PEA normalized to the first quarter" if ra_es_eph else "proxy: wage-pressure 0.6 · activity-slack 0.25 · inflation-lag 0.15",
            note=f"latest quarter: {reserve_army[-1]['q']}" if ra_es_eph and reserve_army else None),
    ]
    # c, v, s: en modo CGI no existen (no_disponible, con lo que requieren); en modo fiscal son grupos de flujos.
    req_cvs = dec.get("requiere") or {}
    for clave, valor, nombre in (("c", c, "Constant Capital"), ("v", v, "Variable Capital"), ("s", s, "Surplus Value")):
        nd = valor is None and dec.get("estado") == "no_disponible"
        kpis.append(kpi(clave, flow_labels.get(clave, nombre), valor, unit, TONE_NEUTRAL,
                        status="no_disponible" if nd else None,
                        requires=req_cvs.get(clave) if nd else None))

    # Capa convencional (feedback de Pablo, paso 5): datos observados y referencias rotuladas.
    if conv:
        base = f"period average of annualized quarters ({conv['trimestres']} q)"
        if cobertura:
            base = (f"average of the {cobertura['trimestres_cgi']} of {cobertura['trimestres_periodo']} quarters "
                    "of the period that the CGI covers (from 2016-Q1)")
        cob = ({"trimestres_cgi": cobertura["trimestres_cgi"], "trimestres_periodo": cobertura["trimestres_periodo"]}
               if cobertura else None)

        def nivel(x):
            return None if x is None else round(x * scale, 2)
        kpis += [
            kpi("conv_rta", "Compensation of employees (RTA)", nivel(conv["rta"]), unit, TONE_GREEN, base,
                coverage=cob),
            kpi("conv_imb", "Mixed income (IMB)", nivel(conv["imb"]), unit, TONE_NEUTRAL, base, coverage=cob),
            kpi("conv_ebe", "Gross operating surplus (EBE) — reference, not s", nivel(conv["ebe"]), unit, TONE_NEUTRAL,
                "gross: still contains fixed-capital consumption and taxes are not added"),
            kpi("conv_ci", "Intermediate consumption 2024 — reference, does not exhaust c",
                nivel(conv["ci_referencia_2024"]), unit, TONE_NEUTRAL,
                conv["ci_rotulo"] if conv["ci_referencia_2024"] is not None else "available only for periods that include 2024"),
            kpi("conv_part_sal", "Wage share (RTA / VAB)",
                None if conv["participacion_salarial"] is None else round(conv["participacion_salarial"] * 100, 2), "%",
                TONE_GREEN, "conventional indicator"),
            kpi("conv_part_ajust", f"Adjusted labor share, α = {conv['alpha']:g} (scenario)",
                None if conv["participacion_laboral_ajustada_alpha"] is None else round(conv["participacion_laboral_ajustada_alpha"] * 100, 2), "%",
                TONE_NEUTRAL, "(RTA + α·IMB) / VAB — not variable capital (D1a/D1b)", status="escenario"),
            kpi("conv_ebe_rta", "EBE / RTA — conventional benchmark (not s/v)", conv["benchmark_ebe_rta"], "x",
                TONE_NEUTRAL, "gross ratio; s/v needs D2–D5"),
        ]

    cats = ["c", "v", "s"]
    src = flows.get("sources", [])
    cat_offset = len(src)
    cat_idx = {c: cat_offset + i for i, c in enumerate(cats)}
    sankey = {
        "nodes": [{"name": s["name"], "side": "source"} for s in src] + [
            {"name": c, "side": "category", "category": c} for c in cats
        ],
        "links": [
            {
                "source": i,
                "target": cat_idx[SOURCE_CATEGORIES.get(s["name"], "s")],
                "source_name": s["name"],
                "target_name": SOURCE_CATEGORIES.get(s["name"], "s"),
                "value": round(s["value"] * scale, 2),
            }
            for i, s in enumerate(src)
        ],
        "matrix": None,
    }

    # EPH (Encuesta Permanente de Hogares) overlay — real INDEC microdata
    eph = report.get("eph")
    if eph and eph.get("quarter_count", 0) > 0:
        desglose = eph.get("Desglose_EIR", {})
        # Las tasas son promedios de los trimestres con EPH; el desglose del EIR es solo del último (eph_processor).
        con_eph = [r["q"] for r in reserve_army if r.get("eph_raw")]
        promedio = f"average, {con_eph[0]} to {con_eph[-1]} ({len(con_eph)} quarters)" if con_eph else None
        ultimo = f"{con_eph[-1]} only (latest quarter)" if con_eph else None
        kpis.extend([
            kpi("eph_status", "EPH Data", "Available", "",
                TONE_GREEN, f"INDEC EPH ({eph.get('quarter_count', 0)} quarters)"),
            kpi("eph_desempleo", "Unemployment Rate (EPH)", eph.get("Tasa_Desempleo_pct", 0), "%",
                TONE_RED if (eph.get("Tasa_Desempleo_pct", 0) or 0) > 10 else TONE_AMBER,
                "Tasa de Desempleo — INDEC EPH", note=promedio),
            kpi("eph_informalidad", "Informal Employment (EPH)", eph.get("Tasa_Informalidad_Asalariada_pct", 0), "%",
                TONE_RED if (eph.get("Tasa_Informalidad_Asalariada_pct", 0) or 0) > 40 else TONE_AMBER,
                "Tasa de Informalidad — asalariados sin descuento jubilatorio", note=promedio),
            kpi("eph_precarizacion", "Precarization Rate (EPH)", eph.get("Tasa_Precarizacion_General_pct", 0), "%",
                TONE_AMBER,
                "Informales + cuentapropia precaria / ocupados totales", note=promedio),
            kpi("eph_eir_pea", "EIR / PEA Ratio (EPH)", eph.get("EIR_sobre_PEA_pct", 0), "%",
                TONE_RED if (eph.get("EIR_sobre_PEA_pct", 0) or 0) > 20 else TONE_AMBER,
                "Población sobrante relativa / PEA — Ejército Industrial de Reserva", note=promedio),
            kpi("eph_eir_flotante", "EIR Flotante (EPH)",
                desglose.get("Flotante_pct_del_EIR", 0), "%",
                TONE_NEUTRAL, "Desocupados ≤ 1 año + subocupados + asalariados informales", note=ultimo),
            kpi("eph_eir_latente", "EIR Latente (EPH)",
                desglose.get("Latente_pct_del_EIR", 0), "%",
                TONE_NEUTRAL, "Desalentados + trabajadores familiares sin remuneración", note=ultimo),
            kpi("eph_eir_estancado", "EIR Estancado (EPH)",
                desglose.get("Estancado_pct_del_EIR", 0), "%",
                TONE_AMBER, "Desocupados que buscan hace más de 1 año", note=ultimo),
        ])

    # Tabla trimestral: la capa convencional observada (CGI). La serie c/v/s modelada ya no se muestra (H6).
    if conv:
        partes = {p["trimestre"].replace("-T", "-Q"): p for p in participaciones(conv["trimestral"])["por_trimestre"]}
        matrix = {
            "kind": "convencional",
            "columns": [
                {"key": "q", "label": "Quarter"},
                {"key": "rta", "label": "RTA", "scale": True},
                {"key": "imb", "label": "IMB", "scale": True},
                {"key": "ebe", "label": "EBE", "scale": True},
                {"key": "oins", "label": "OINS", "scale": True},
                {"key": "vab", "label": "VAB", "scale": True},
                {"key": "participacion_salarial", "label": "RTA/VAB", "pct": True},
                # Ya vienen en % (python/participaciones.py): la tabla no multiplica ni divide.
                {"key": "ebe_pct", "label": "EBE/VAB", "en_pct": True},
                {"key": "imb_pct", "label": "IMB/VAB", "en_pct": True},
            ],
            "unit": unit,
            "nota": "INDEC CGI as published (annualized quarterly values). c, v, s not available until Hito B. "
                    "Current pesos, not seasonally adjusted: compare shares, not amounts, and against the same quarter "
                    "of the previous year.",
            "rows": [
                {**r, **{k: (round(r[k] * scale, 2) if r.get(k) is not None else None)
                         for k in ("rta", "imb", "ebe", "oins", "vab")},
                 "ebe_pct": partes[r["q"]]["ebe"], "imb_pct": partes[r["q"]]["imb"]}
                for r in conv["trimestral"]
            ],
        }
    else:
        matrix = {"kind": "no_disponible", "columns": [], "unit": unit, "rows": [],
                  "nota": report.get("quarterly_nota") or report.get("convencional_nota")
                  or "no quarterly series available"}

    salida = {"charts": charts, "kpis": kpis, "matrix": matrix,
              "reserveArmy": reserve_army, "sankey": sankey, "raw": report, "coverage": cobertura,
              "eph": report.get("eph")}
    if source_mode == "cgi_imo" and mode == "usd":
        salida["sin_conversion_usd"] = True  # la pantalla avisa que los montos siguen en pesos
    if conv:
        salida["participaciones"] = participaciones(conv["trimestral"])
    return salida


# --------------------------------------------------------------------------- #
# App C — Super-Sankey reproduction pipelines
# --------------------------------------------------------------------------- #
def build_app_c(period, mode, report):
    dept = report["department_totals"]
    matrix = report["departmental_flow_matrix"]
    unit = report.get("flows_unit", "T ARS")
    cou_available = report.get("cou_available", False)

    # Vista de redistribución fiscal: grupos por sector, sin c/v/s ni balances de
    # reproducción (los flujos fiscales no son producción; ver reproduction_metrics).
    dept_labels = ["Group I\n(production)", "Group II\n(consumption)", "Group III\n(finance/state)"]
    src_vals = [dept["sources"][d] for d in (1, 2, 3)]
    dst_vals = [dept["destinations"][d] for d in (1, 2, 3)]
    charts = {
        "x": dept_labels,
        "traces": [
            _bar("Revenue (sources)", dept_labels, src_vals, unit),
            _bar("Spending (destinations)", dept_labels, dst_vals, unit),
        ],
        "layout_hint": {"title": f"Fiscal redistribution by sector group — {period}"},
    }

    kpis = [
        kpi("dept1", "Group I (production) · revenue", dept["sources"][1], unit),
        kpi("dept2", "Group II (consumption) · revenue", dept["sources"][2], unit),
        kpi("dept3", "Group III (finance/state) · revenue", dept["sources"][3], unit,
            TONE_AMBER),
        kpi("reproduction_status", "Reproduction schemas", "Not computed", "",
            TONE_AMBER, report.get("reproduction_note")),
        kpi("cou_status", "COU Data", "Available" if cou_available else "Not Available", "",
            TONE_GREEN if cou_available else TONE_AMBER,
            "INDEC COU 2018 (Supply and Use Tables)"),
    ]

    # COU: datos de producción reales, mostrados aparte (no se mezclan con lo fiscal)
    if cou_available:
        cou_fd = report.get("cou_final_demand", {})
        cou_va = report.get("cou_dept_value_added", {})
        cou_unit = "thousand ARS 2018 (COU)"

        if cou_fd:
            kpis.extend([
                kpi("cou_household", "Household Consumption (COU)", cou_fd.get("household_consumption"), cou_unit,
                    TONE_NEUTRAL, "Final demand from COU"),
                kpi("cou_government", "Government Consumption (COU)", cou_fd.get("government_consumption"), cou_unit,
                    TONE_NEUTRAL),
                kpi("cou_exports", "Exports (COU)", cou_fd.get("exports"), cou_unit,
                    TONE_GREEN),
                kpi("cou_investment", "Investment (COU)", cou_fd.get("gross_fixed_capital_formation"), cou_unit,
                    TONE_GREEN),
            ])

        if cou_va:
            for d in (1, 2, 3):
                dept_name = f"Dept {d}"
                vab = cou_va.get("dept_vab", {}).get(str(d))   # regla 3: falta = None, no 0
                vbp = cou_va.get("dept_vbp", {}).get(str(d))
                kpis.extend([
                    kpi(f"cou_vab_{d}", f"{dept_name} VAB (COU)", vab, cou_unit,
                        TONE_NEUTRAL, "Gross Value Added at basic prices"),
                    kpi(f"cou_vbp_{d}", f"{dept_name} VBP (COU)", vbp, cou_unit,
                        TONE_NEUTRAL, "Gross Production at basic prices"),
                ])

    m = matrix["matrix"]
    sankey = {
        "nodes": [
            {"name": f"Group {i}", "full_name": GROUP_NAMES[i],
             "index": i - 1} for i in (1, 2, 3)
        ],
        "links": [
            {"source": i - 1, "target": j - 1, "value": m[i][j],
             "source_dept": i, "target_dept": j}
            for i in (1, 2, 3) for j in (1, 2, 3) if m[i][j] > 0
        ],
        "matrix": m,
        "row_totals": matrix["row_totals"],
        "col_totals": matrix["col_totals"],
        "detailed_pipeline": report["pipeline"],
        "unit": unit,
        "cou_available": cou_available,
        "cou_dept_flow_matrix": report.get("cou_dept_flow_matrix"),
    }

    return {"charts": charts, "kpis": kpis, "sankey": sankey, "raw": report}


BUILDERS = {
    "a": build_app_a,
    "b": build_app_b,
    "c": build_app_c,
}
