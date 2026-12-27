// Tooltip content for the Fiscal Redistribution tab (App C), keyed by KPI `key` and by panel id.
// The Marxian Accounts tooltips live in lib/textos/cuentas.js (both languages).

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
  pipeline: {
    title: 'Detailed Pipeline',
    body: 'The full source → destination edge list underlying the aggregated Sankey, with group paths.',
  },
}
