'use client'

// Fiscal Redistribution tab (App C; formerly "Integrated Reproduction") — render pass over the
// python/reproduction_metrics.py payload:
//   * Super-Sankey diagram of the 3x3 inter-department flow matrix
//   * Departmental flow matrix table (row/col totals)
//   * Why the reproduction schemas are not computed
//   * Detailed pipeline edge list

import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Loader2, AlertTriangle, GitBranch, Repeat, Grid3X3, Scale } from 'lucide-react'
import { useDashboard } from '@/lib/dashboard-context'
import { KpiCard, useEnginePayload } from '@/components/PythonEngineView'
import InfoTip from '@/components/InfoTip'
import { REPRODUCTION_KPI_TIPS, REPRODUCTION_PANEL_TIPS } from '@/lib/constants/engineTips'
import { REPRODUCTION } from '@/lib/constants/testIds'
import ExperimentalBanner from '@/components/ExperimentalBanner'
import SuperSankey from '@/components/SuperSankey'

const CARD_TITLE = 'text-xs font-mono uppercase tracking-widest text-amber-300'
const fmt = (n, d = 2) =>
  n === null || n === undefined || Number.isNaN(n) ? '—' : Number(n).toLocaleString('en-US', { minimumFractionDigits: d, maximumFractionDigits: d })

const DEPT_META = [
  { id: '1', short: 'Group I',   label: 'Group I — Production-linked',      color: '#22d3ee', tint: 'text-cyan-300 border-cyan-500/40 bg-cyan-500/10' },
  { id: '2', short: 'Group II',  label: 'Group II — Consumption-linked',     color: '#ffb020', tint: 'text-amber-300 border-amber-500/40 bg-amber-500/10' },
  { id: '3', short: 'Group III', label: 'Group III — Finance / State', color: '#f6465d', tint: 'text-red-400 border-red-500/40 bg-red-500/10' },
]

function Panel({ icon: Icon, title, sub, tip, children, className = '', ...rest }) {
  const titleEl = (
    <CardTitle className={`${CARD_TITLE} ${tip ? 'inline-flex items-center gap-1 cursor-help border-b border-dotted border-amber-500/30' : ''}`}>
      {title}
      {tip && <span className="text-[9px] text-amber-500/70">?</span>}
    </CardTitle>
  )
  return (
    <Card className={`bg-card/40 border-border ${className}`} {...rest}>
      <CardHeader className="pb-2">
        <div className="flex items-center gap-2">
          <Icon className="w-4 h-4 text-cyan-400" />
          {tip ? <InfoTip tip={tip}>{titleEl}</InfoTip> : titleEl}
        </div>
        {sub && <div className="text-[9px] font-mono text-muted-foreground">{sub}</div>}
      </CardHeader>
      <CardContent className="pt-0">{children}</CardContent>
    </Card>
  )
}

export default function ReproductionView() {
  const { period, mode, realTerm } = useDashboard()

  const { data, isPending, isError, error, refetch } = useEnginePayload('c', { period, mode, realTerm })

  const payload = data?.payload
  const kpis = payload?.kpis || []
  const sankey = payload?.sankey
  const raw = payload?.raw || {}
  const matrix = sankey?.matrix
  const row_totals = sankey?.row_totals
  const col_totals = sankey?.col_totals
  const unit = raw?.departmental_flow_matrix?.unit || sankey?.unit || 'T ARS'
  const pipeline = raw?.pipeline
  const edges = pipeline?.edges || []

  return (
    <div className="container mx-auto px-4 py-6">
      <div className="mb-4">
        <ExperimentalBanner>
          This tab is not part of the validated reference account (Hito A). It regroups fiscal flows
          (reclassified, not value categories); reproduction balances need the supply-and-use tables (COU)
          and are not built yet.
        </ExperimentalBanner>
      </div>
      {/* Header */}
      <div className="mb-1 font-mono text-[10px] uppercase tracking-[0.3em] text-amber-400/80" data-testid={REPRODUCTION.engineStatus}>
        Engine {data?.engine || 'app-c'} // {period} // {mode} // real-term {realTerm}%
      </div>
      <div className="flex items-center justify-between flex-wrap gap-2 mb-1">
        <h1 className="text-xl font-mono font-bold tracking-widest text-amber-300 uppercase text-glow">
          Fiscal Redistribution
        </h1>
        <div className="flex items-center gap-1.5 text-[9px] font-mono text-slate-500">
          <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 blink" />
          {isPending ? 'ENGINE RUNNING' : 'ENGINE LIVE'}
        </div>
      </div>
      <p className="mb-6 text-[11px] font-mono text-muted-foreground max-w-3xl">
        Fiscal flows (revenue → spending) grouped by the sector they touch: Group I — production-linked · Group II —
        consumption-linked · Group III — finance/state. This is a redistribution view: taxes and spending redistribute
        income already generated, so they are not classified as c / v / s and do not feed reproduction schemas.
      </p>

      {isPending && (
        <div className="flex items-center gap-2 text-[11px] font-mono text-slate-400 py-12">
          <Loader2 className="w-4 h-4 animate-spin text-amber-400" />
          RUNNING ENGINE app-c · {period} · {mode} · RT {realTerm}%
        </div>
      )}

      {isError && (
        <div className="rounded-sm border border-red-500/40 bg-red-500/5 p-4 my-4">
          <div className="flex items-center gap-2 text-[11px] font-mono uppercase tracking-wider text-red-400">
            <AlertTriangle className="w-4 h-4" /> Reproduction engine failed
          </div>
          <div className="mt-1 text-[10px] font-mono text-red-300/70 break-all">{String(error?.message || error)}</div>
          <button
            onClick={refetch}
            className="mt-3 px-3 py-1 text-[10px] font-mono uppercase tracking-wider rounded-sm border border-red-500/40 text-red-300 hover:bg-red-500/10 transition-colors"
          >
            Retry
          </button>
        </div>
      )}

      {!isPending && !isError && payload && (
        <>
          {/* KPI grid */}
          {kpis.length > 0 && (
            <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-3 mb-5" data-testid={REPRODUCTION.kpiGrid}>
              {kpis.map((k) => <KpiCard key={k.key} k={k} tip={REPRODUCTION_KPI_TIPS[k.key]} />)}
            </div>
          )}

          {/* Super-Sankey */}
          <Panel
            icon={GitBranch}
            title="Super-Sankey · Revenue → Spending by Group"
            tip={REPRODUCTION_PANEL_TIPS.sankey}
            sub={`Group i → Group j fiscal flow matrix · unit ${unit}`}
            className="mb-5"
          >
            <div data-testid={REPRODUCTION.sankeyCard}>
              <SuperSankey data={sankey} unit={unit} height={380} />
            </div>
            {sankey?.detailed_pipeline && (
              <div className="mt-1.5 text-[9px] font-mono text-slate-500">
                {sankey.detailed_pipeline.nodes?.length} pipeline nodes // {sankey.detailed_pipeline.edges?.length} edges
                {' '}— diagram above aggregates at group level.
              </div>
            )}
          </Panel>

          <div className="grid grid-cols-1 xl:grid-cols-2 gap-4 mb-5">
            {/* Departmental flow matrix */}
            <Panel
              icon={Grid3X3}
              title="Fiscal Flow Matrix by Group"
              tip={REPRODUCTION_PANEL_TIPS.flow_matrix}
              sub={`Fiscal flows grouped I/II/III · ${unit}`}
              data-testid={REPRODUCTION.flowMatrix}
            >
              {matrix ? (
                <table className="w-full border-collapse font-mono text-[10px]">
                  <thead>
                    <tr className="text-muted-foreground uppercase tracking-wider">
                      <th className="text-left py-1.5 pr-2 border-b border-border/60">source \ target</th>
                      {DEPT_META.map((m) => (
                        <th key={m.id} className="text-right px-2 py-1.5 border-b border-border/60" style={{ color: m.color }}>{m.short}</th>
                      ))}
                      <th className="text-right pl-2 py-1.5 border-b border-border/60">row Σ</th>
                    </tr>
                  </thead>
                  <tbody>
                    {DEPT_META.map((m) => (
                      <tr key={m.id} className="hover:bg-muted/20 transition-colors">
                        <td className="py-1 pr-2 whitespace-nowrap" style={{ color: m.color }}>{m.short}</td>
                        {DEPT_META.map((n) => {
                          const v = matrix[m.id]?.[n.id]
                          const intra = m.id === n.id
                          return (
                            <td
                              key={n.id}
                              className={`px-2 py-1 text-right rounded-sm tabular ${
                                intra
                                  ? 'bg-cyan-500/10 text-cyan-300 border border-cyan-500/30'
                                  : v > 0
                                    ? 'bg-amber-500/10 text-amber-300 border border-amber-500/30'
                                    : 'text-slate-600'
                              }`}
                            >
                              {fmt(v)}
                            </td>
                          )
                        })}
                        <td className="pl-2 py-1 text-right text-slate-200 tabular border-t border-border/40">{fmt(row_totals[m.id])}</td>
                      </tr>
                    ))}
                  </tbody>
                  <tfoot>
                    <tr className="text-muted-foreground uppercase tracking-wider">
                      <td className="py-1.5 pr-2 border-t border-border/40">col Σ</td>
                      {DEPT_META.map((n) => (
                        <td key={n.id} className="px-2 py-1.5 text-right border-t border-border/40 tabular" style={{ color: n.color }}>{fmt(col_totals[n.id])}</td>
                      ))}
                      <td className="pl-2 py-1.5 text-right border-t border-border/40 text-slate-300 tabular">
                        {fmt(DEPT_META.reduce((s, m) => s + (row_totals[m.id] || 0), 0))}
                      </td>
                    </tr>
                  </tfoot>
                </table>
              ) : (
                <div className="text-[10px] font-mono text-slate-500 py-4 text-center">NO MATRIX IN PAYLOAD</div>
              )}
            </Panel>

            <Panel
              icon={Scale}
              title="Reproduction Schemas · Not Computed"
              sub="Fiscal flows are redistribution, not production"
              data-testid={REPRODUCTION.notComputed}
            >
              <div className="text-[10px] font-mono text-slate-400 leading-relaxed space-y-2">
                <p>{raw?.reproduction_note}</p>
                <p className="text-slate-500">
                  The c / v / s value matrix and the simple and expanded reproduction balances were removed from this
                  view: computed on taxes and spending they produced large &quot;imbalances&quot; that only reflected
                  fiscal redistribution. They will return once the schemas are built from production data by branch.
                </p>
              </div>
            </Panel>
          </div>

          {/* Detailed pipeline edge list */}
          <Panel
            icon={Repeat}
            title="Detailed Pipeline · Source → Destination Edges"
            tip={REPRODUCTION_PANEL_TIPS.pipeline}
            sub={`${pipeline?.nodes?.length || 0} nodes // ${edges.length} edges // unit ${pipeline?.unit || unit}`}
            data-testid={REPRODUCTION.pipelineEdges}
          >
            {edges.length > 0 ? (
              <div className="max-h-[340px] overflow-auto no-scrollbar">
                <table className="w-full border-collapse font-mono text-[10px]">
                  <thead className="sticky top-0 bg-[#0a0e1a] z-10">
                    <tr className="text-muted-foreground uppercase tracking-wider">
                      <th className="text-left py-1.5 pr-2 border-b border-border/60">source</th>
                      <th className="text-left px-2 py-1.5 border-b border-border/60">target</th>
                      <th className="text-right px-2 py-1.5 border-b border-border/60">value</th>
                      <th className="text-right px-2 py-1.5 border-b border-border/60">group path</th>
                    </tr>
                  </thead>
                  <tbody>
                    {edges.map((e, i) => (
                      <tr key={i} className="hover:bg-muted/20 transition-colors">
                        <td className="py-1 pr-2 text-slate-300 whitespace-nowrap">{e.source}</td>
                        <td className="px-2 py-1 text-cyan-300/90 whitespace-nowrap">{e.target}</td>
                        <td className="px-2 py-1 text-right text-slate-200 tabular">{fmt(e.value)}</td>
                        <td className="px-2 py-1 text-right text-slate-400 tabular">
                          {e.source_department} → {e.target_department}
                          {e.intra_department && <span className="ml-1.5 px-1 py-0.5 rounded-sm border border-cyan-500/30 bg-cyan-500/10 text-cyan-300 text-[8px] uppercase">intra</span>}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            ) : (
              <div className="text-[10px] font-mono text-slate-500 py-4 text-center">NO PIPELINE EDGES</div>
            )}
          </Panel>
        </>
      )}
    </div>
  )
}
