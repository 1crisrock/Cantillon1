// Tooltip content for the Marxian Accounts (App B) and Integrated
// Reproduction (App C) tabs. Keyed by KPI `key` (from the Python payload)
// and by panel id. Consumed via <InfoTip tip={...}> in KpiCard / panels.

// ---- Marxian Accounts (App B) ----
export const MARXIAN_KPI_TIPS = {
  rate_of_surplus_value: {
    title: 'Rate of Surplus Value (s′)',
    body: 'The rate of exploitation: surplus value relative to the wages that reproduce labor power. s′ > 1 means labor produces more surplus than it receives back in wages.',
    formula: "s′ = s / v",
  },
  organic_composition: {
    title: 'Organic Composition (c/v)',
    body: 'How capital-intensive value flows are: constant capital (means of production) relative to variable capital (labor). Rising composition = capital displacing living labor.',
    formula: 'q = c / v',
  },
  rate_of_profit: {
    title: 'Rate of Profit (p′)',
    body: 'Surplus value over total capital advanced. Tends to fall as the organic composition rises (Marx’s tendency of the rate of profit to fall).',
    formula: "p′ = s / (c + v)",
  },
  reserve_army: {
    title: 'Reserve Army Index',
    body: 'Relative surplus population — the pool of un/under-used labor that disciplines wages. Composite index, 100 = series start. Higher = more labor-market slack.',
    formula: 'wage-pressure 0.6 · activity-slack 0.25 · inflation-lag 0.15',
  },
  c: {
    title: 'Constant Capital (c)',
    body: 'Value transferred from means of production (machinery, inputs). It preserves and transfers value but creates no new value.',
    formula: 'means of production',
  },
  v: {
    title: 'Variable Capital (v)',
    body: 'Value advanced as wages to reproduce labor power. The only component of capital that creates new value.',
    formula: 'reproduction of labor power',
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
    title: 'Rate of Exploitation Matrix',
    body: 'Per-quarter value decomposition into c, v and s with derived ratios. Cell colors flag high exploitation (s/v), composition (c/v) and profitability (p′).',
    formula: "s′ = s/v · q = c/v · p′ = s/(c+v)",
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
