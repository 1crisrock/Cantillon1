'use client'

// Marxian Accounts dashboard tab (App B).
// Live data from /api/python?app=b — re-fetches automatically when the global
// controls change (policy period, USD/ARS parity, real-term slider).

import { useState } from 'react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Loader2, AlertTriangle, Factory, Scale, Users } from 'lucide-react'
import { useDashboard } from '@/lib/dashboard-context'
import { KpiCard, useEnginePayload } from '@/components/PythonEngineView'
import InfoTip from '@/components/InfoTip'
import { MARXIAN_KPI_TIPS, MARXIAN_PANEL_TIPS } from '@/lib/constants/engineTips'
import { ConventionalTable, ReserveArmyChart } from '@/components/MarxianCharts'
import { MARXIAN } from '@/lib/constants/testIds'

const CARD_TITLE = 'text-xs font-mono uppercase tracking-widest text-amber-300'

// Card title with an optional "INFO ::" hover tooltip (dotted underline + ?).
function TipTitle({ tip, children }) {
  const title = (
    <CardTitle className={`${CARD_TITLE} ${tip ? 'inline-flex items-center gap-1 cursor-help border-b border-dotted border-amber-500/30' : ''}`}>
      {children}
      {tip && <span className="text-[9px] text-amber-500/70">?</span>}
    </CardTitle>
  )
  return tip ? <InfoTip tip={tip}>{title}</InfoTip> : title
}

export default function MarxianView() {
  const { period, mode, realTerm } = useDashboard()

  // Source is chosen by the reader, never by data availability (H4): no 'auto'.
  const [source, setSource] = useState('cgi_imo')
  const { data, isPending, isError, error, refetch } = useEnginePayload('b', { period, mode, realTerm, source })

  const payload = data?.payload
  const kpis = payload?.kpis || []
  const matrix = payload?.matrix
  const reserveArmy = payload?.reserveArmy || []
  const sourceMode = payload?.raw?.source_mode || source

  return (
    <div className="container mx-auto px-4 py-6">
      {/* Header */}
      <div className="mb-1 font-mono text-[10px] uppercase tracking-[0.3em] text-amber-400/80">
        Engine {data?.engine || 'app-b'} // {period} // {mode} // real-term {realTerm}%
      </div>
      <div className="flex items-center justify-between flex-wrap gap-2 mb-1">
        <h1 className="text-xl font-mono font-bold tracking-widest text-amber-300 uppercase text-glow">
          Marxian Value Accounts
        </h1>
        <div className="flex items-center gap-2">
          <div data-testid={MARXIAN.sourceToggle} className="flex items-center rounded-sm border border-border overflow-hidden text-[9px] font-mono uppercase tracking-wider">
            {[
              { id: 'cgi_imo', label: 'INDEC CGI', testId: MARXIAN.sourceCgi },
              { id: 'fiscal', label: 'Fiscal flows (reclassified)', testId: MARXIAN.sourceFiscal },
            ].map((o) => (
              <button
                key={o.id}
                type="button"
                data-testid={o.testId}
                onClick={() => setSource(o.id)}
                className={`px-2 py-0.5 ${source === o.id ? 'bg-amber-500/15 text-amber-300' : 'text-slate-500 hover:text-slate-300'}`}
              >
                {o.label}
              </button>
            ))}
          </div>
          <span data-testid={MARXIAN.sourceBadge} className={`text-[9px] font-mono uppercase tracking-wider px-2 py-0.5 rounded-sm border ${
            sourceMode === 'cgi_imo'
              ? 'border-emerald-500/40 text-emerald-400 bg-emerald-500/10'
              : 'border-slate-500/40 text-slate-400 bg-slate-500/5'
          }`}>
            DATA: {sourceMode === 'cgi_imo' ? 'CGI-IMO (INDEC)' : 'FISCAL FLOWS RECLASSIFIED'}
          </span>
          <div className="flex items-center gap-1.5 text-[9px] font-mono text-slate-500">
            <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 blink" />
            {isPending ? 'ENGINE RUNNING' : 'ENGINE LIVE'}
          </div>
        </div>
      </div>
      <p className="mb-6 text-[11px] font-mono text-muted-foreground max-w-3xl">
        Conventional account first: INDEC CGI aggregates as published, plus labeled references (intermediate
        consumption does not exhaust c; gross operating surplus is not s). c, v, s, s′ = s/v, q = c/v and p′ show
        «not available» until the Marxian transformation (decisions D1b–D6) is approved and built.
      </p>

      {isPending && (
        <div className="flex items-center gap-2 text-[11px] font-mono text-slate-400 py-12">
          <Loader2 className="w-4 h-4 animate-spin text-amber-400" />
          RUNNING ENGINE app-b · {period} · {mode} · RT {realTerm}%
        </div>
      )}

      {isError && (
        <div className="rounded-sm border border-red-500/40 bg-red-500/5 p-4 my-4">
          <div className="flex items-center gap-2 text-[11px] font-mono uppercase tracking-wider text-red-400">
            <AlertTriangle className="w-4 h-4" /> Marxian engine failed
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
            <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-3 mb-5">
              {kpis.map((k) => <KpiCard key={k.key} k={k} tip={MARXIAN_KPI_TIPS[k.key]} />)}
            </div>
          )}

          <div className="grid grid-cols-1 xl:grid-cols-2 gap-4 mb-5">
            {/* 1. Marxian categories — not available in Hito A */}
            <Card className="bg-card/40 border-border">
              <CardHeader className="pb-2">
                <div className="flex items-center gap-2">
                  <Factory className="w-4 h-4 text-cyan-400" />
                  <TipTitle tip={MARXIAN_PANEL_TIPS.occ}>c / v / s · s′ · c/v · p′ — Not Available</TipTitle>
                </div>
                <div className="text-[9px] font-mono text-muted-foreground">
                  Marxian categories are not residuals of the national accounts
                </div>
              </CardHeader>
              <CardContent className="pt-0 text-[10px] font-mono text-slate-400 leading-relaxed space-y-2">
                <p>c needs intermediate consumption plus fixed-capital consumption (D4, D5). v and s need the productive /
                  unproductive labor split (D2) and the treatment of mixed income (D1b), taxes (D3) and wages (D6).
                  The rate of profit needs advanced capital (capital stock and turnover), not annual flows.</p>
                <p className="text-slate-500">Until those decisions are approved, this tab shows the conventional account and
                  labeled references only. Taxes and the inflation tax are never added to s: they redistribute value
                  already produced.</p>
              </CardContent>
            </Card>

            {/* 2. Conventional account by quarter (INDEC CGI) */}
            <Card className="bg-card/40 border-border">
              <CardHeader className="pb-2">
                <div className="flex items-center gap-2">
                  <Scale className="w-4 h-4 text-amber-400" />
                  <TipTitle tip={MARXIAN_PANEL_TIPS.exploitation}>
                    {matrix?.kind === 'convencional' ? 'Conventional Account by Quarter · INDEC CGI' : 'Quarterly Series · Not Shown'}
                  </TipTitle>
                </div>
                <div className="text-[9px] font-mono text-muted-foreground">
                  {matrix?.kind === 'convencional'
                    ? 'Observed values: compensation, mixed income, operating surplus, other net taxes, value added'
                    : 'Fiscal flows are per-period snapshots; the modeled quarterly path is hidden (not observed data)'}
                </div>
              </CardHeader>
              <CardContent className="pt-0">
                <ConventionalTable matrix={matrix} />
              </CardContent>
            </Card>
          </div>

          {/* 3. Relative Surplus Population — Industrial Reserve Army */}
          <Card className="bg-card/40 border-border mb-5">
            <CardHeader className="pb-2">
              <div className="flex items-center justify-between flex-wrap gap-2">
                <div className="flex items-center gap-2">
                  <Users className="w-4 h-4 text-red-400" />
                  <TipTitle tip={MARXIAN_PANEL_TIPS.reserve_army}>Relative Surplus Population · Industrial Reserve Army</TipTitle>
                </div>
                <div className="text-[9px] font-mono text-muted-foreground">
                  {payload?.eph?.quarter_count
                    ? 'EPH-based · EIR / PEA · first quarter = 100'
                    : 'PROXY index (not EPH) · 100 = series start · wage-pressure 0.6 · activity-slack 0.25 · inflation-lag 0.15'}
                </div>
              </div>
            </CardHeader>
            <CardContent className="pt-0">
              <ReserveArmyChart data={reserveArmy} />
            </CardContent>
          </Card>

          {/* 4. CGI-IMO Panel — INDEC National Accounts */}
          {payload?.raw?.cgi_imo && (
            <Card className="bg-card/40 border-border mb-5">
              <CardHeader className="pb-2">
                <div className="flex items-center gap-2">
                  <Factory className="w-4 h-4 text-emerald-400" />
                  <CardTitle className={CARD_TITLE}>CGI-IMO · INDEC National Accounts</CardTitle>
                </div>
                <div className="text-[9px] font-mono text-muted-foreground">
                  Real INDEC data: value added, labor income, mixed income, EBE, tax revenue, employment
                </div>
              </CardHeader>
              <CardContent className="pt-0">
                <div className="grid grid-cols-2 md:grid-cols-3 gap-3">
                  {payload.raw.cgi_imo.series?.map((s) => {
                    const varName = s._id?.variable
                    const label = {
                      RTA_PCT: 'RTA % VAB',
                      EBE_PCT: 'EBE % VAB',
                      OTROS_IMP_PCT: 'Net Taxes % VAB',
                      IMO_JOBS: 'IMO Jobs (thousand)',
                    }[varName] || varName
                    return (
                      <div key={varName} className="rounded-sm border border-border/60 bg-black/20 px-3 py-2">
                        <div className="text-[9px] font-mono uppercase tracking-wider text-muted-foreground mb-1">
                          {label}
                        </div>
                        <div className="text-lg font-mono font-bold text-emerald-300">
                          {s.latest_value != null ? Number(s.latest_value).toFixed(1) : '—'}
                          <span className="text-[9px] text-muted-foreground ml-1">
                            {varName.includes('PCT') ? '%' : 'k'}
                          </span>
                        </div>
                        <div className="text-[8px] font-mono text-slate-500 mt-0.5">
                          {s.count} obs · {s.min_period} → {s.max_period}
                        </div>
                      </div>
                    )
                  })}
                </div>
              </CardContent>
            </Card>
          )}

          {/* Methodology note */}
          <div className="rounded-sm border border-border/60 bg-black/20 px-3 py-2 text-[9px] font-mono text-slate-500 leading-relaxed">
            {sourceMode === 'cgi_imo'
              ? 'CONVENTIONAL ACCOUNT :: INDEC CGI (distribution 323.1). Period levels are the average of annualized quarters, never their sum. Intermediate consumption comes from the annual 2024 production account (VBP − VAB) and is a reference: it does not exhaust constant capital.'
              : 'FISCAL FLOWS RECLASSIFIED :: budget flows grouped as «c / v / s» for comparison only. They redistribute value already produced and are not value categories; no ratios are computed on them and the modeled quarterly path is not shown.'}
          </div>
        </>
      )}
    </div>
  )
}
