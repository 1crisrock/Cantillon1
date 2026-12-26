'use client'

// Shared renderer for the Python engine tabs (App B / App C).
// Fetches /api/python?app=<id>&period=&mode= and renders a Bloomberg-style
// KPI grid plus a summary of available chart traces. Sankey/plot rendering
// lands in a later UI pass.

import { useState, useEffect, useCallback, useRef } from 'react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Loader2, AlertTriangle, GitBranch, BarChart3 } from 'lucide-react'
import { useDashboard } from '@/lib/dashboard-context'
import InfoTip from '@/components/InfoTip'
import { ENGINE } from '@/lib/constants/testIds'

export const TONE_CLASS = {
  positive: 'value-up text-glow-up',
  critical: 'value-down text-glow-down',
  warning: 'text-amber-300',
  neutral: 'text-slate-200',
}

export async function fetchPayload(app, period, mode, realTerm = 100, accumulationRate = 0.5, source = null) {
  const sourceParam = source ? `&source=${source}` : ''
  const r = await fetch(
    `/api/python?app=${app}&period=${period}&mode=${mode}&real_term=${realTerm}&accumulation_rate=${accumulationRate}${sourceParam}`,
    { cache: 'no-store' },
  )
  if (!r.ok) {
    let msg = `HTTP ${r.status}`
    try {
      // The bridge answers {error: {tipo, mensaje}} since C7 (H22); older answers had a plain string.
      const err = (await r.json()).error
      msg = (typeof err === 'string' ? err : err?.mensaje && `${err.tipo}: ${err.mensaje}`) || msg
    } catch { /* body was not JSON: keep the HTTP status message */ }
    throw new Error(msg)
  }
  return r.json()
}

// Plain useState/useEffect data hook for the Python engine tabs — mirrors the
// Cantillon tab's fetch pattern, which is reliable in this environment. We
// avoid react-query here because its client observers were left unsubscribed
// after App-Router hydration (isPending stuck true even though the fetch
// resolved 200). Refetches whenever any dependency in `deps` changes.
// `inicial`: answer already rendered by the server; used only if it matches the current controls.
export function useEnginePayload(app, { period, mode, realTerm = 100, accumulationRate = 0.5, source = null, inicial = null }) {
  const [servida] = useState(() => (inicial && inicial.period === period && inicial.mode === mode
    && inicial.real_term === realTerm && inicial.source === source ? inicial : null))
  const omitirPrimerPedido = useRef(Boolean(servida))
  const [data, setData] = useState(servida)
  const [isPending, setIsPending] = useState(!servida)
  const [error, setError] = useState(null)
  const [nonce, setNonce] = useState(0)

  const refetch = useCallback(() => setNonce((n) => n + 1), [])

  useEffect(() => {
    if (omitirPrimerPedido.current) { omitirPrimerPedido.current = false; return undefined }
    let cancelled = false
    setIsPending(true)
    setError(null)
    fetchPayload(app, period, mode, realTerm, accumulationRate, source)
      .then((json) => { if (!cancelled) { setData(json); setIsPending(false) } })
      .catch((e) => { if (!cancelled) { setError(e); setIsPending(false) } })
    return () => { cancelled = true }
  }, [app, period, mode, realTerm, accumulationRate, source, nonce])

  return { data, isPending, isError: !!error, error, refetch }
}

// The engine marks each indicator's state (C7); the card shows it, never infers it (C9).
// No status = an observed or computed value.
const STATUS_STYLE = {
  ok: { label: 'OK', cls: 'border-emerald-500/40 text-emerald-300 bg-emerald-500/10' },
  no_disponible: { label: 'Not available', cls: 'border-slate-500/40 text-slate-400 bg-slate-500/10' },
  pendiente: { label: 'Pending', cls: 'border-amber-500/40 text-amber-300 bg-amber-500/10' },
  bloqueado: { label: 'Blocked', cls: 'border-red-500/40 text-red-300 bg-red-500/10' },
  parcial: { label: 'Partial', cls: 'border-orange-500/40 text-orange-300 bg-orange-500/10' },
  escenario: { label: 'Scenario', cls: 'border-sky-500/40 text-sky-300 bg-sky-500/10' },
}

function requiresText(req) {
  if (req == null) return null
  if (Array.isArray(req)) return req.join(', ')
  return String(req)
}

export function KpiCard({ k, tip }) {
  const st = k.status ? STATUS_STYLE[k.status] : null
  const muted = k.status === 'no_disponible' || k.status === 'pendiente' || k.status === 'bloqueado'
  const req = requiresText(k.requires)
  const cov = k.coverage
  const label = (
    <div className={`flex items-center gap-1 min-w-0 max-w-full ${tip ? 'cursor-help w-fit border-b border-dotted border-muted-foreground/40' : ''}`}>
      <span className="text-[9px] font-mono uppercase tracking-widest text-muted-foreground truncate" title={k.label}>
        {k.label}
      </span>
      {tip && <span className="text-[9px] font-mono text-amber-500/70">?</span>}
    </div>
  )
  return (
    <Card data-testid={`${ENGINE.kpiCard}-${k.key}`} data-status={k.status || 'value'} className="bg-card/50 border-border relative overflow-hidden">
      <div className="absolute inset-0 grid-neon opacity-40 pointer-events-none" />
      <CardContent className="p-3 relative">
        <div className="flex items-start justify-between gap-2">
          <div className="min-w-0 flex-1 overflow-hidden">{tip ? <InfoTip tip={tip}>{label}</InfoTip> : label}</div>
          {st && (
            <span data-testid={`${ENGINE.kpiStatus}-${k.key}`} className={`shrink-0 px-1.5 py-0.5 rounded-sm border text-[8px] font-mono uppercase tracking-wider ${st.cls}`}>
              {st.label}
            </span>
          )}
        </div>
        <div className="mt-1 flex items-baseline gap-1.5">
          <span className={`text-2xl font-mono font-bold tabular ${muted ? 'text-slate-500' : TONE_CLASS[k.tone] || 'text-slate-200'}`}>
            {typeof k.value === 'number' ? k.value.toLocaleString('en-US', { maximumFractionDigits: 2 }) : (k.value ?? 'Not available')}
          </span>
          {k.unit && k.value != null && <span className="text-[10px] font-mono text-muted-foreground">{k.unit}</span>}
        </div>
        {k.formula && (
          <div className="mt-1 text-[9px] font-mono text-slate-500 truncate" title={k.formula}>
            {k.formula}
          </div>
        )}
        {k.note && <div className="mt-0.5 text-[9px] font-mono text-slate-500 leading-tight">{k.note}</div>}
        {req && muted && !(k.formula || '').includes('requires') && (
          <div className="mt-0.5 text-[9px] font-mono text-slate-500 truncate" title={`requires: ${req}`}>
            requires: {req}
          </div>
        )}
        {cov && (
          <div data-testid={`${ENGINE.kpiCoverage}-${k.key}`} className="mt-0.5 text-[9px] font-mono text-orange-300/80">
            coverage: {cov.trimestres_cgi} of {cov.trimestres_periodo} quarters
          </div>
        )}
      </CardContent>
    </Card>
  )
}

function ChartSummary({ charts }) {
  if (!charts) return null
  return (
    <Card className="bg-card/40 border-border">
      <CardHeader className="pb-2">
        <div className="flex items-center gap-2">
          <BarChart3 className="w-4 h-4 text-cyan-400" />
          <CardTitle className="text-xs font-mono uppercase tracking-widest text-cyan-300">Chart Traces Available</CardTitle>
        </div>
      </CardHeader>
      <CardContent>
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-3">
          {Object.entries(charts).map(([key, cfg]) => {
            const traces = cfg?.traces || []
            const labels = traces.map((t) => t?.name || t?.label || '').filter(Boolean)
            return (
              <div key={key} className="rounded-sm border border-border/60 bg-black/20 p-2.5">
                <div className="flex items-center justify-between">
                  <span className="text-[10px] font-mono uppercase tracking-wider text-slate-300">{key}</span>
                  <span className="text-[9px] font-mono text-muted-foreground">{traces.length} traces</span>
                </div>
                {labels.length > 0 && (
                  <div className="mt-1.5 flex flex-wrap gap-1">
                    {labels.map((l) => (
                      <span key={l} className="px-1.5 py-0.5 rounded-sm bg-cyan-500/10 border border-cyan-500/20 text-[9px] font-mono text-cyan-300">
                        {l}
                      </span>
                    ))}
                  </div>
                )}
              </div>
            )
          })}
        </div>
      </CardContent>
    </Card>
  )
}

export default function PythonEngineView({ app, title, blurb, extras }) {
  const { period, mode, realTerm } = useDashboard()

  const { data, isPending, isError, error, refetch } = useEnginePayload(app, { period, mode, realTerm })

  const payload = data?.payload
  const kpis = payload?.kpis || []

  return (
    <div className="container mx-auto px-4 py-6">
      <div className="mb-1 font-mono text-[10px] uppercase tracking-[0.3em] text-amber-400/80">
        Engine {data?.engine || `app-${app}`} // {period} // {mode}
      </div>
      <h1 className="text-xl font-mono font-bold tracking-widest text-amber-300 uppercase text-glow">{title}</h1>
      {blurb && <p className="mt-1 mb-5 text-[11px] font-mono text-muted-foreground max-w-2xl">{blurb}</p>}
      {extras}

      {isPending && (
        <div className="flex items-center gap-2 text-[11px] font-mono text-slate-400 py-12">
          <Loader2 className="w-4 h-4 animate-spin text-amber-400" />
          RUNNING ENGINE app-{app} · {period} · {mode}
        </div>
      )}

      {isError && (
        <div className="rounded-sm border border-red-500/40 bg-red-500/5 p-4 my-4">
          <div className="flex items-center gap-2 text-[11px] font-mono uppercase tracking-wider text-red-400">
            <AlertTriangle className="w-4 h-4" /> Engine app-{app} failed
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

      {!isPending && !isError && (
        <>
          {kpis.length > 0 ? (
            <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-3 mb-5">
              {kpis.map((k) => <KpiCard key={k.key} k={k} />)}
            </div>
          ) : (
            <div className="rounded-sm border border-dashed border-border p-6 text-center font-mono text-[10px] text-slate-500 mb-5">
              NO KPIs IN PAYLOAD
            </div>
          )}

          {payload?.sankey ? (
            <Card className="bg-card/40 border-border mb-5">
              <CardHeader className="pb-2">
                <div className="flex items-center gap-2">
                  <GitBranch className="w-4 h-4 text-amber-400" />
                  <CardTitle className="text-xs font-mono uppercase tracking-widest text-amber-300">Sankey Pipeline</CardTitle>
                </div>
              </CardHeader>
              <CardContent>
                <div className="text-[10px] font-mono text-slate-400">
                  {payload.sankey.nodes ? `${payload.sankey.nodes.length} nodes` : ''}
                  {payload.sankey.links ? ` // ${payload.sankey.links.length} links` : ''}
                  {payload.sankey.matrix ? ` // matrix ${payload.sankey.matrix.length}×${payload.sankey.matrix[0]?.length || 0}` : ''}
                  <span className="text-slate-500"> — diagram render pending</span>
                </div>
              </CardContent>
            </Card>
          ) : null}

          <ChartSummary charts={payload?.charts} />
        </>
      )}
    </div>
  )
}
