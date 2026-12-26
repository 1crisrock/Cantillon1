// Tooltip content for the Marxian Accounts (App B) and Integrated
// Reproduction (App C) tabs. Keyed by KPI `key` (from the Python payload)
// and by panel id. Consumed via <InfoTip tip={...}> in KpiCard / panels.

// ---- Marxian Accounts (App B) ----
export const MARXIAN_KPI_TIPS = {
  rate_of_surplus_value: {
    title: 'Rate of Surplus Value (s′) · Not available',
    body: 'Needs surplus value and variable capital built from productive labor (D2) with explicit treatment of mixed income, taxes and depreciation (D1b, D3–D6). Not computed until those decisions are approved.',
    formula: "s′ = s / v",
  },
  organic_composition: {
    title: 'Organic Composition (c/v) · Not available',
    body: 'Needs constant capital (intermediate consumption plus fixed-capital consumption) and variable capital. Intermediate consumption alone does not exhaust c.',
    formula: 'q = c / v',
  },
  rate_of_profit: {
    title: 'Rate of Profit (p′) · Not available',
    body: 'Needs advanced capital — fixed-capital stock, inventories and the turnover of variable capital — not annual flows of inputs and wages.',
    formula: "p′ = s / (c + v), with advanced capital",
  },
  reserve_army: {
    title: 'Reserve Army Index',
    body: 'With EPH microdata: EIR / PEA normalized to the first quarter. Without EPH (periods before 2024): a PROXY built from wage pressure, activity slack and inflation — not a measurement.',
    formula: 'EPH: EIR / PEA · proxy: 0.6 · 0.25 · 0.15',
  },
  c: {
    title: 'Constant Capital (c) · Not available',
    body: 'Value transferred by the means of production: intermediate consumption plus wear of fixed capital. Not a residual of value added. In fiscal mode this field is a group of budget flows, not c.',
    formula: 'CI + fixed-capital consumption',
  },
  v: {
    title: 'Variable Capital (v) · Not available',
    body: 'Wages of productive labor. Mixed income allocated with α is a conventional adjusted labor share, not variable capital.',
    formula: 'RTA of productive labor (D2, D6)',
  },
  s: {
    title: 'Surplus Value (s) · Not available',
    body: 'Produced by productive labor and later distributed as profit, interest, rent and taxes. Taxes on products (VAT, export duties) will count once, net of subsidies; income tax is already inside profits. The inflation tax is still under discussion.',
    formula: 'D2–D5',
  },
  conv_ci: {
    title: 'Intermediate Consumption · Reference',
    body: 'VBP − VAB from the annual 2024 production account (INDEC). A conventional reference: it does not exhaust constant capital, which also includes the wear of fixed capital.',
    formula: 'CI = VBP − VAB (annual 2024)',
  },
  conv_ebe: {
    title: 'Gross Operating Surplus · Reference',
    body: 'As published by INDEC. Gross: it still contains fixed-capital consumption. It is not surplus value, and no taxes are added to it.',
    formula: 'EBE (INDEC CGI)',
  },
  conv_part_ajust: {
    title: 'Adjusted Labor Share · Scenario',
    body: 'Compensation plus a share α of mixed income, over value added. A conventional indicator: the part of mixed income attributed to labor is not variable capital.',
    formula: '(RTA + α·IMB) / VAB',
  },
  eph_eir_pea: {
    title: 'Industrial Reserve Army (EIR / PEA)',
    body: 'Relative surplus population as a share of the economically active population, from INDEC EPH microdata. Sum of three mutually exclusive forms (Marx, Capital I, ch. 23): floating, latent and stagnant. Unemployed people looking for work for one year or less count as floating (team decision Q15, 15-dec-2026); those looking for more than a year count as stagnant.',
    formula: 'EIR = floating + latent + stagnant',
  },
  eph_eir_flotante: {
    title: 'Floating Population',
    body: 'Workers repelled and re-attracted by accumulation: unemployed looking for work for one year or less (EPH PP10A 1–4), underemployed for lack of hours (INTENSI 1) and wage earners without pension contributions (PP07H 2). Including the recent unemployed was decided by the team (Q15).',
    formula: 'unemployed ≤ 1 yr + underemployed + informal wage earners',
  },
  eph_eir_latente: {
    title: 'Latent Population',
    body: 'Inactive people who stopped looking because they got tired of searching (EPH PP02E 3) plus unpaid family workers (CAT_OCUP 4).',
    formula: 'discouraged + unpaid family workers',
  },
  eph_eir_estancado: {
    title: 'Stagnant Population',
    body: 'Unemployed people who have been looking for work for more than one year (EPH PP10A 5).',
    formula: 'unemployed > 1 yr',
  },
  s: {
    title: 'Surplus Value (s)',
    body: 'Value captured above the cost of reproducing labor — the source of profit, interest, rent and, here, fiscal extraction.',
    formula: 'capture above reproduction',
  },
}

export const MARXIAN_PANEL_TIPS = {
  occ: {
    title: 'Organic Composition · c/v',
    body: 'Quarterly path of c/v. A rising line means capital is displacing labor over time; the dashed line marks the period mean.',
    formula: 'q = c / v',
  },
  exploitation: {
    title: 'Conventional Account by Quarter',
    body: 'INDEC generation-of-income account as published: compensation (RTA), mixed income (IMB), gross operating surplus (EBE), other net taxes on production (OINS) and value added (VAB). These are not c, v or s. Amounts are in current pesos and include inflation: read the shares.',
    formula: 'VAB = RTA + IMB + EBE + OINS',
  },
  reserve_army: {
    title: 'Industrial Reserve Army',
    body: 'The relative surplus population over time — surplus labor that regulates wage levels. Index baseline 100 = series start.',
  },
}

// ---- Fiscal Redistribution (App C; formerly Integrated Reproduction) ----
export const REPRODUCTION_KPI_TIPS = {
  reproduction_status: {
    title: 'Reproduction Schemas',
    body: 'Not computed: fiscal flows redistribute income already generated and are not c / v / s. Schemas will be rebuilt from production data by branch (COU + CGI).',
  },
  dept1: {
    title: 'Group I · Revenue',
    body: 'Tax revenue attributed to production-linked sources (export duties, fuel tax, PAIS tax). This is fiscal revenue, not output of means of production.',
  },
  dept2: {
    title: 'Group II · Revenue',
    body: 'Tax revenue attributed to consumption-linked sources (VAT, social security). This is fiscal revenue, not output of means of consumption.',
  },
  dept3: {
    title: 'Group III · Revenue',
    body: 'Revenue from income, financial and monetary sources (income tax, debits & credits, inflation tax, debt issuance).',
  },
  balance_i: {
    title: 'Simple Balance I',
    body: 'Simple-reproduction residual for Dept I. Near 0 means Dept I exactly replaces the economy’s consumed constant capital (equilibrium).',
    formula: 'balance I = X₁ − c',
  },
  balance_ii: {
    title: 'Simple Balance II',
    body: 'Simple-reproduction residual for Dept II. Near 0 means consumption goods exactly match wages plus consumed surplus (equilibrium).',
    formula: 'balance II = X₂ − v − s',
  },
  accumulation_rate: {
    title: 'Accumulation Rate',
    body: 'Share of surplus value reinvested rather than consumed. Drives expanded reproduction — higher = faster accumulation of new c and v.',
    formula: 'Δ(c+v) share of s',
  },
  delta_c_total: {
    title: 'Accumulated Constant Capital (Δc)',
    body: 'Economy-wide surplus reinvested into constant capital — new means of production funded from accumulated surplus.',
  },
  delta_v_total: {
    title: 'Accumulated Variable Capital (Δv)',
    body: 'Economy-wide surplus reinvested into variable capital — the additional wage fund (labor power) funded from accumulated surplus.',
  },
}

export const REPRODUCTION_PANEL_TIPS = {
  sankey: {
    title: 'Super-Sankey · Revenue → Spending by Group',
    body: 'The Group i → Group j fiscal flow matrix rendered as a Sankey. Left nodes are revenue groups (row totals); right nodes are spending groups (column totals).',
  },
  flow_matrix: {
    title: 'Fiscal Flow Matrix by Group',
    body: '3×3 matrix of fiscal flows grouped by sector (I / II / III), with row and column totals. It measures redistribution, not Marx\'s departments of production.',
  },
  value_category: {
    title: 'Value Category Matrix · c/v/s',
    body: 'Destination-side decomposition of each department’s inflows into c (constant), v (variable) and s (surplus value).',
  },
  simple_balance: {
    title: 'Simple Reproduction · Equilibrium',
    body: 'Equilibrium check: X₁ − c and X₂ − v − s. Residuals near 0 mean the schema reproduces itself without growth.',
  },
  expanded: {
    title: 'Expanded Reproduction · Accumulation',
    body: 'Surplus reinvested (set by the accumulation rate) into Δc and Δv per department, driving economic growth beyond simple reproduction.',
  },
  pipeline: {
    title: 'Detailed Pipeline',
    body: 'The full source → destination edge list underlying the aggregated Sankey, with department paths and source/target flow kinds.',
  },
}
