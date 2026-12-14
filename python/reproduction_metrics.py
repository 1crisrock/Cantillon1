"""App C metric engine — Super-Sankey reproduction pipelines.

Structures the fiscal flows as Marxian reproduction schemas (Das Kapital II,
ch. 20-21): every source/destination is assigned to a department

  Dept I   — means of production (energy, export duties, fuel)
  Dept II  — means of consumption (wages, pensions, health/education, transport)
  Dept III — money / finance / state apparatus (debt, quasi-fiscal, banking)

Outputs:
  * departmental_flow_matrix — 3x3 inter-department Sankey topology from the links
  * department_totals        — source/destination value per department
  * value_category_matrix    — c/v/s decomposition per department (reuses marxian_metrics)
  * simple_reproduction      — equilibrium residual for reproduction without growth
  * expanded_reproduction    — accumulation paths + equilibrium residual with growth
  * build_pipeline           — annotated edges/nodes ready for the Super-Sankey viz
"""
from __future__ import annotations

from . import data_loader
from .marxian_metrics import DESTINATION_CATEGORIES, SOURCE_CATEGORIES, _classify

DEPT_NAMES = {1: "Dept I (means of production)", 2: "Dept II (means of consumption)", 3: "Dept III (money/finance/state)"}

# Base de los datos de App C. Mientras sea fiscal, la pestaña es una vista de
# redistribución agrupada por sector, no un esquema de reproducción.
FISCAL_BASIS = "fiscal_redistribution"
GROUP_NAMES = {1: "Group I (production-linked)", 2: "Group II (consumption-linked)", 3: "Group III (finance/state)"}
REPRODUCTION_NOTE = (
    "Fiscal flows (taxes → spending) redistribute income already generated; they are not c, v, s. "
    "Reproduction schemas (Capital II, ch. 20-21) need production data by branch (COU + CGI) "
    "and are not computed on this basis."
)

DEPT_SOURCE: dict[str, int] = {
    "Export Duties": 1,
    "Fuel Tax": 1,
    "PAIS Tax": 1,
    "IVA (VAT)": 2,
    "Social Security": 2,
    "Income Tax": 3,
    "Debits & Credits": 3,
    "Inflation Tax": 3,
    "Debt Issuance": 3,
    "Other Taxes": 3,
}

DEPT_DESTINATION: dict[str, int] = {
    "Energy Subsidies": 1,
    "ANSES (Pensions)": 2,
    "Transport Subsidies": 2,
    "Public Wages": 2,
    "Health & Education": 2,
    "Debt Interest": 3,
    "Provinces": 3,
    "Other Ministries": 3,
    "BCRA Quasi-Fiscal": 3,
    "Energy Sector": 1,
    "Banking (LEBAC)": 3,
    "Banking (LELIQ)": 3,
    "Banking (LEFI/BOPREAL)": 3,
    "Transport Concess.": 2,
    "Public Employment": 3,
    "Debt Holders": 3,
    "Aerolineas AR": 2,
    "YPF": 1,
    "YPF (nacionaliz.)": 1,
    "Mining": 1,
    "Manufacturing": 1,
}


def department_of(name: str, side: str) -> int:
    mapping = DEPT_SOURCE if side == "source" else DEPT_DESTINATION
    return mapping.get(name, 3)  # unknown names default to Dept III (residual category)


def department_totals(flows: dict) -> dict:
    src = {d: 0.0 for d in DEPT_NAMES}
    dst = {d: 0.0 for d in DEPT_NAMES}
    for s in flows.get("sources", []):
        src[department_of(s["name"], "source")] += s["value"]
    for d in flows.get("destinations", []):
        dst[department_of(d["name"], "destination")] += d["value"]
    return {
        "sources": {k: round(v, 2) for k, v in src.items()},
        "destinations": {k: round(v, 2) for k, v in dst.items()},
    }


def departmental_flow_matrix(flows: dict) -> dict:
    """3x3 inter-department flow matrix built from the links."""
    m = {i: {j: 0.0 for j in DEPT_NAMES} for i in DEPT_NAMES}
    for link in flows.get("links", []):
        i = department_of(link["source"], "source")
        j = department_of(link["target"], "destination")
        m[i][j] += link["value"]
    rounded = {i: {j: round(v, 2) for j, v in row.items()} for i, row in m.items()}
    return {
        "matrix": rounded,
        "row_totals": {i: round(sum(row.values()), 2) for i, row in m.items()},
        "col_totals": {j: round(sum(m[i][j] for i in DEPT_NAMES), 2) for j in DEPT_NAMES},
        "unit": flows.get("unit", "T ARS"),
    }


def value_category_matrix(flows: dict) -> dict:
    """c/v/s decomposition per department (destinations are the accounting side)."""
    by_dept = {}
    for dept in DEPT_NAMES:
        dest_items = [d for d in flows.get("destinations", []) if department_of(d["name"], "destination") == dept]
        src_items = [s for s in flows.get("sources", []) if department_of(s["name"], "source") == dept]
        dest_totals, _ = _classify(dest_items, DESTINATION_CATEGORIES)
        src_totals, _ = _classify(src_items, SOURCE_CATEGORIES)
        by_dept[dept] = {
            "name": DEPT_NAMES[dept],
            "destinations": {k: round(v, 2) for k, v in dest_totals.items()},
            "sources": {k: round(v, 2) for k, v in src_totals.items()},
        }
    return by_dept


def simple_reproduction(flows: dict) -> dict:
    """Equilibrium checks for reproduction without accumulation.

    Balance I: Dept I output  == constant capital consumed in all departments
    Balance II: Dept II output == wages + consumed surplus in all departments
    """
    depts = value_category_matrix(flows)
    totals = department_totals(flows)
    x1 = totals["sources"][1]
    x2 = totals["sources"][2]
    c_total = sum(depts[d]["destinations"]["c"] for d in DEPT_NAMES)
    v_total = sum(depts[d]["destinations"]["v"] for d in DEPT_NAMES)
    s_total = sum(depts[d]["destinations"]["s"] for d in DEPT_NAMES)
    bal_i = x1 - c_total
    bal_ii = x2 - (v_total + s_total)
    return {
        "dept_I_output": round(x1, 2),
        "dept_II_output": round(x2, 2),
        "constant_capital_c": round(c_total, 2),
        "variable_capital_v": round(v_total, 2),
        "surplus_value_s": round(s_total, 2),
        "balance_I_x1_minus_c": round(bal_i, 2),
        "balance_II_x2_minus_v_minus_s": round(bal_ii, 2),
        "balanced": abs(bal_i) < 0.05 and abs(bal_ii) < 0.05,
        "note": "Empirical data will not balance exactly; residuals measure schema imbalance.",
    }


def expanded_reproduction(flows: dict, accumulation_rate: float = 0.5) -> dict:
    """Accumulation path per department + equilibrium residuals.

    A share `accumulation_rate` of each department's surplus is reinvested,
    split between constant and variable capital in the department's own
    organic composition; the rest is consumed.
    """
    depts = value_category_matrix(flows)
    totals = department_totals(flows)
    acc = {}
    for dept in DEPT_NAMES:
        d = depts[dept]["destinations"]
        c, v, s = d["c"], d["v"], d["s"]
        s_acc = accumulation_rate * s
        base = c + v
        if base > 0:
            dc = s_acc * c / base
            dv = s_acc * v / base
        else:
            dc = dv = 0.0
        acc[dept] = {
            "c": round(c, 2),
            "v": round(v, 2),
            "s": round(s, 2),
            "s_accumulated": round(s_acc, 2),
            "delta_c": round(dc, 2),
            "delta_v": round(dv, 2),
            "s_consumed": round(s - s_acc, 2),
        }
    c1 = acc[1]["c"] + acc[1]["delta_c"]
    c2 = acc[2]["c"] + acc[2]["delta_c"]
    v1 = acc[1]["v"] + acc[1]["delta_v"]
    v2 = acc[2]["v"] + acc[2]["delta_v"]
    bal_i = totals["sources"][1] - (c1 + c2)
    bal_ii = totals["sources"][2] - (
        v1 + v2 + acc[1]["s_consumed"] + acc[2]["s_consumed"] + acc[3]["s_consumed"]
    )

    # Economy-wide accumulation path — surplus reinvested across the whole base,
    # so accumulation is well-defined even when a single dept holds all surplus
    # (e.g. dept III with a zero capital base).
    c_tot = sum(depts[d]["destinations"]["c"] for d in DEPT_NAMES)
    v_tot = sum(depts[d]["destinations"]["v"] for d in DEPT_NAMES)
    s_tot = sum(depts[d]["destinations"]["s"] for d in DEPT_NAMES)
    s_acc = accumulation_rate * s_tot
    base = c_tot + v_tot
    dc_tot = s_acc * c_tot / base if base > 0 else 0.0
    dv_tot = s_acc * v_tot / base if base > 0 else 0.0
    economy_wide = {
        "c": round(c_tot, 2),
        "v": round(v_tot, 2),
        "s": round(s_tot, 2),
        "s_accumulated": round(s_acc, 2),
        "delta_c": round(dc_tot, 2),
        "delta_v": round(dv_tot, 2),
        "s_consumed": round(s_tot - s_acc, 2),
    }

    return {
        "accumulation_rate": accumulation_rate,
        "departments": acc,
        "economy_wide": economy_wide,
        "dept_I_output": round(totals["sources"][1], 2),
        "dept_II_output": round(totals["sources"][2], 2),
        "balance_I_x1_minus_c1dc1_c2dc2": round(bal_i, 2),
        "balance_II_x2_minus_consumption": round(bal_ii, 2),
    }


def build_pipeline(flows: dict) -> dict:
    """Super-Sankey pipeline: annotated nodes + edges ready for the visualization."""
    nodes = []
    seen = set()
    for side, items in (("source", flows.get("sources", [])), ("destination", flows.get("destinations", []))):
        for item in items:
            name = item["name"]
            if name in seen:
                continue
            seen.add(name)
            dept = department_of(name, side)
            kind = (SOURCE_CATEGORIES if side == "source" else DESTINATION_CATEGORIES).get(name, "s")
            nodes.append({"name": name, "value": round(item["value"], 2), "side": side,
                          "department": dept, "department_name": DEPT_NAMES[dept], "kind": kind})
    edges = []
    for link in flows.get("links", []):
        i = department_of(link["source"], "source")
        j = department_of(link["target"], "destination")
        edges.append({
            "source": link["source"],
            "target": link["target"],
            "value": round(link["value"], 2),
            "source_department": i,
            "target_department": j,
            "source_kind": SOURCE_CATEGORIES.get(link["source"], "s"),
            "target_kind": DESTINATION_CATEGORIES.get(link["target"], "s"),
            "intra_department": i == j,
        })
    return {"nodes": nodes, "edges": edges, "unit": flows.get("unit", "T ARS"),
            "department_names": DEPT_NAMES}


# --------------------------------------------------------------------------- #
# COU-enhanced reproduction metrics
# --------------------------------------------------------------------------- #
def _augment_flows_with_cou(flows: dict, cou: dict) -> dict:
    """Augment fiscal flows with COU inter-departmental data.

    Adds COU-derived edges to the Sankey pipeline while preserving
    existing fiscal flow structure. The COU data provides actual
    economic inter-department flows from Argentina's Supply and Use Tables.
    """
    dept_flow = cou.get("dept_flow_matrix", {})
    dept_va = cou.get("dept_value_added", {})
    matrix = dept_flow.get("matrix", {})

    # Build COU-derived links for the Sankey
    cou_links = []
    dept_labels = {
        1: "Dept I (Production)",
        2: "Dept II (Consumption)",
        3: "Dept III (Finance/State)",
    }

    for src_dept in range(1, 4):
        for tgt_dept in range(1, 4):
            val = matrix.get(src_dept, {}).get(tgt_dept, 0.0)
            if val > 0:
                cou_links.append({
                    "source": f"COU {dept_labels[src_dept]}",
                    "target": f"COU {dept_labels[tgt_dept]}",
                    "value": round(val, 2),
                    "source_department": src_dept,
                    "target_department": tgt_dept,
                    "source_kind": "c",
                    "target_kind": "c",
                    "intra_department": src_dept == tgt_dept,
                    "cou_derived": True,
                })

    # Augment the flows dict with COU data
    augmented = dict(flows)

    # Add COU sources and destinations for the Sankey nodes
    cou_sources = []
    cou_destinations = []
    for dept in range(1, 4):
        vab = dept_va.get("dept_vab", {}).get(dept, 0.0)
        vbp = dept_va.get("dept_vbp", {}).get(dept, 0.0)
        ui = dept_va.get("dept_intermediate", {}).get(dept, 0.0)

        cou_sources.append({
            "name": f"COU {dept_labels[dept]}",
            "value": round(vbp, 2),
            "department": dept,
            "cou_derived": True,
        })
        cou_destinations.append({
            "name": f"COU {dept_labels[dept]}",
            "value": round(ui + vab, 2),
            "department": dept,
            "cou_derived": True,
        })

    # Merge: keep existing edges, add COU edges
    existing_links = augmented.get("links", [])
    augmented["links"] = existing_links + cou_links
    augmented["cou_available"] = True
    augmented["cou_data"] = cou

    return augmented


def cou_enhanced_value_category(flows: dict, cou: dict) -> dict:
    """Enhanced c/v/s decomposition using COU data.

    Uses COU value-added breakdown instead of fiscal flow classification:
    - c = intermediate consumption (from COU utilization matrix)
    - v = compensation of employees (approximated from VAB)
    - s = gross operating surplus + taxes (approximated from VAB)
    """
    dept_va = cou.get("dept_value_added", {})
    dept_flow = cou.get("dept_flow_matrix", {})
    # JSON serializes int keys as strings; normalize to int lookups
    dept_intermediate_raw = dept_va.get("dept_intermediate", {})
    dept_vab_raw = dept_va.get("dept_vab", {})
    dept_intermediate = {int(k): v for k, v in dept_intermediate_raw.items()}
    dept_vab = {int(k): v for k, v in dept_vab_raw.items()}

    by_dept = {}
    for dept in DEPT_NAMES:
        c = dept_intermediate.get(dept, 0.0)
        vab = dept_vab.get(dept, 0.0)

        # Approximate v/s split from VAB (standard 60/40 split for Argentina)
        # NOTE: The COU Excel does not decompose VAB into remuneraciones (v) and
        # excedente operativo (s). This 60/40 ratio is a provisional approximation
        # based on Argentina's structural ratios from EPF/RNT surveys.
        # TODO: Replace with actual data from INDEC RNT or EPF when available.
        v = vab * 0.6  # compensation of employees ~60% of VAB
        s = vab * 0.4  # gross operating surplus ~40% of VAB

        by_dept[dept] = {
            "name": DEPT_NAMES[dept],
            "c": round(c, 2),
            "v": round(v, 2),
            "s": round(s, 2),
            "vab": round(vab, 2),
            "source": "COU 2018",
        }

    return by_dept


def compute_all(period: str = "milei", mode: str = "nominal",
                accumulation_rate: float = 0.5,
                ds: data_loader.DataSource | None = None) -> dict:
    ds = ds or data_loader.DataSource()
    flows = ds.fiscal_flows(period, mode)

    # COU se carga aparte y NO se mezcla con los flujos fiscales: antes se sumaban
    # links del COU (millones de pesos 2018) a links fiscales (T ARS del período).
    cou = None
    warnings: list[dict] = []
    try:
        cou = ds.cou_matrix(2018)
    except Exception as e:
        # Fall back to hardcoded assignments, but leave the reason visible (H10)
        warnings.append(data_loader.error_warning("cou", e))

    # Los flujos fiscales (recaudación → gasto) miden redistribución de un ingreso ya
    # generado, no producción: no son c, v, s ni alimentan los esquemas de reproducción
    # (Marx, El capital II, cap. 20-21). Ver «Del excedente al atesoramiento», §4 (problema 6)
    # y §5.3. Los esquemas reales se reconstruirán desde COU + CGI por rama.
    pipeline = build_pipeline(flows)
    for e in pipeline["edges"]:
        e["source_kind"] = e["target_kind"] = None
    for n in pipeline["nodes"]:
        n["kind"] = None

    result = {
        "period": period,
        "mode": mode,
        "basis": FISCAL_BASIS,
        "reproduction_valid": False,
        "reproduction_note": REPRODUCTION_NOTE,
        "flows_unit": flows.get("unit", "T ARS"),
        "cou_available": cou is not None,
        "department_totals": department_totals(flows),
        "departmental_flow_matrix": departmental_flow_matrix(flows),
        # Se dejan de calcular sobre flujos fiscales (no tienen sentido como c/v/s):
        "value_category_matrix": None,
        "simple_reproduction": None,
        "expanded_reproduction": None,
        "accumulation_rate": accumulation_rate,
        "pipeline": pipeline,
        "warnings": [*ds.warnings, *warnings],
    }

    # Add COU-enhanced metrics if available
    if cou:
        # cou_enhanced_value_category se omite: reparte v/s con un 60/40 supuesto, sin dato.
        result["cou_dept_flow_matrix"] = cou.get("dept_flow_matrix", {})
        result["cou_dept_value_added"] = cou.get("dept_value_added", {})
        result["cou_final_demand"] = cou.get("final_demand_totals", {})
        result["cou_sector_aggregation"] = cou.get("sector_aggregation", {})

    return result


if __name__ == "__main__":
    for period in ("kirchner", "macri", "fernandez", "milei"):
        report = compute_all(period)
        m = report["departmental_flow_matrix"]
        print(f"[{period.upper():9s}] dept matrix I->II->III: "
              f"I={m['row_totals'][1]:6.1f} II={m['row_totals'][2]:6.1f} III={m['row_totals'][3]:6.1f} | "
              f"edges={len(report['pipeline']['edges'])} | basis={report['basis']}")
