"""App C, pestaña experimental: flujos fiscales agrupados por sector, y el COU 2018 aparte.

Es una vista de redistribución. Los esquemas de reproducción (El capital II, caps. 20-21) necesitan datos de producción por rama y no
están construidos: en C10 se borraron los que se calculaban sobre impuestos y gastos (H8) y el reparto 60/40 del COU (H7).
"""
from __future__ import annotations

from . import data_loader
from .fiscal_reclasificado import clasificar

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
    """Grupo de un flujo. Un nombre desconocido es un error: antes caía en el grupo III sin aviso (H9)."""
    return clasificar(name, DEPT_SOURCE if side == "source" else DEPT_DESTINATION, side)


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
            nodes.append({"name": name, "value": round(item["value"], 2), "side": side,
                          "department": dept, "department_name": DEPT_NAMES[dept]})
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
            "intra_department": i == j,
        })
    return {"nodes": nodes, "edges": edges, "unit": flows.get("unit", "T ARS"),
            "department_names": DEPT_NAMES}


def compute_all(period: str = "milei", mode: str = "nominal",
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
        "pipeline": build_pipeline(flows),
        "warnings": [*ds.warnings, *warnings],
    }

    # Add COU-enhanced metrics if available
    if cou:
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
