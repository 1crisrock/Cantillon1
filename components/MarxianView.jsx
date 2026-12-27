'use client'

// «Cuentas marxistas» (App B). Los números salen de /api/python?app=b y se vuelven a pedir al cambiar los controles.
// Los textos están en lib/textos/cuentas.js y se unen a los números en lib/rotular-cuentas.js.

import { useState } from 'react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Loader2, AlertTriangle, Factory, Scale, Users } from 'lucide-react'
import { useDashboard } from '@/lib/dashboard-context'
import { TONE_CLASS, useEnginePayload } from '@/components/PythonEngineView'
import Cuenta2023 from '@/components/Cuenta2023'
import Participacion2024 from '@/components/Participacion2024'
import InfoTip from '@/components/InfoTip'
import { ConventionalTable, ReserveArmyChart } from '@/components/MarxianCharts'
import { ANCLAS } from '@/lib/anclas'
import { useAncla } from '@/lib/usar-ancla'
import { ENGINE, MARXIAN } from '@/lib/constants/testIds'
import { rellenar } from '@/lib/formato-numeros'
import { rotularKpi, tip } from '@/lib/rotular-cuentas'
import { TEXTOS_CUENTAS } from '@/lib/textos/cuentas'

const FUENTES = { cgi_imo: MARXIAN.sourceCgi, fiscal: MARXIAN.sourceFiscal }
const ESTILO_ESTADO = {
  no_disponible: 'border-slate-500/40 text-slate-300 bg-slate-500/10',
  escenario: 'border-sky-500/40 text-sky-300 bg-sky-500/10',
}

function ConAyuda({ ayuda, t, children }) {
  if (!ayuda) return children
  return (
    <InfoTip tip={ayuda} etiquetas={{ formula: t.formula, fuente: t.fuente }}>
      <span className="cursor-help border-b border-dotted border-slate-500">{children} <span className="text-amber-500/80">?</span></span>
    </InfoTip>
  )
}

function Titulo({ icono: Icono, color, ayuda, t, bajada, children }) {
  return (
    <CardHeader className="pb-2">
      <div className="flex items-center gap-2">
        <Icono className={`h-4 w-4 shrink-0 ${color}`} aria-hidden="true" />
        <CardTitle className="font-mono text-[14px] leading-snug tracking-wide text-amber-300">
          <ConAyuda ayuda={ayuda} t={t}>{children}</ConAyuda>
        </CardTitle>
      </div>
      <p className="text-[12px] text-slate-400">{bajada}</p>
    </CardHeader>
  )
}

function Tarjeta({ k, t }) {
  return (
    <Card data-testid={`${ENGINE.kpiCard}-${k.key}`} data-status={k.status || 'value'} className="relative overflow-hidden border-border bg-card/50">
      <CardContent className="p-4">
        <div className="flex items-start justify-between gap-2">
          <h3 className="text-[13px] leading-snug text-slate-300"><ConAyuda ayuda={k.tip} t={t}>{k.label}</ConAyuda></h3>
          {k.status === 'escenario' && (
            <span data-testid={`${ENGINE.kpiStatus}-${k.key}`} className={`shrink-0 rounded-sm border px-1.5 py-0.5 text-[10px] ${ESTILO_ESTADO.escenario}`}>{k.statusText}</span>
          )}
        </div>
        <p className="mt-1.5 flex flex-wrap items-baseline gap-x-1.5">
          <span className={`tabular font-mono text-[22px] font-bold ${k.muted ? 'text-slate-400' : TONE_CLASS[k.tone] || 'text-slate-200'}`}>{k.value}</span>
          {k.unit && <span className="text-[12px] text-slate-400">{k.unit}</span>}
        </p>
        <div className="mt-1.5 space-y-0.5 text-[12px] leading-snug text-slate-400">
          {k.formula && <p>{k.formula}</p>}
          {k.requires && <p>{k.requires}</p>}
          {k.note && <p>{k.note}</p>}
          {k.coverageText && <p data-testid={`${ENGINE.kpiCoverage}-${k.key}`} className="text-orange-300/90">{k.coverageText}</p>}
        </div>
      </CardContent>
    </Card>
  )
}

export default function MarxianView({ cuentas = null }) {
  const { idioma, t: comun, period, realTerm } = useDashboard()
  useAncla()
  const t = TEXTOS_CUENTAS[idioma]

  // Siempre en pesos: sin botón de moneda hasta que Pablo y Cristian definan qué dólar usar (26-dic-2026).
  // La fuente la elige quien lee, nunca la disponibilidad de datos (H4).
  const [source, setSource] = useState('cgi_imo')
  const { data, isPending, isError, error, refetch } = useEnginePayload('b', { period, mode: 'nominal', realTerm, source, inicial: cuentas })

  const payload = data?.payload
  const fuente = payload?.raw?.source_mode || source
  const convencional = payload?.matrix?.kind === 'convencional'
  const conEph = Boolean(payload?.eph?.quarter_count)

  return (
    <div className="container mx-auto px-4 py-6">
      <p className="mb-1 font-mono text-[12px] text-amber-400/90">{rellenar(t.antetitulo, { periodo: comun.periodos[period] })}</p>
      <div className="mb-2 flex flex-wrap items-center justify-between gap-3">
        <h1 className="font-mono text-[24px] font-bold tracking-wide text-amber-300">{t.titulo}</h1>
        <div className="flex flex-wrap items-center gap-2 text-[12px]">
          <div data-testid={MARXIAN.sourceToggle} className="flex items-center overflow-hidden rounded-sm border border-border">
            {Object.entries(FUENTES).map(([id, testId]) => (
              <button key={id} type="button" data-testid={testId} aria-pressed={source === id} onClick={() => setSource(id)}
                className={`px-2.5 py-1.5 ${source === id ? 'bg-amber-500/15 text-amber-300' : 'text-slate-400 hover:text-slate-200'}`}>
                {t.fuentes[id]}
              </button>
            ))}
          </div>
          <span data-testid={MARXIAN.sourceBadge} className={`rounded-sm border px-2 py-1 ${fuente === 'cgi_imo'
            ? 'border-emerald-500/40 bg-emerald-500/10 text-emerald-400' : 'border-slate-500/40 bg-slate-500/5 text-slate-300'}`}>
            {rellenar(t.datos, { fuente: t.fuentes[fuente] })}
          </span>
        </div>
      </div>
      <p className="mb-6 max-w-3xl text-[14px] leading-relaxed text-slate-300">{t.intro}</p>

      {isPending && (
        <p role="status" className="flex items-center gap-2 py-12 text-[14px] text-slate-300">
          <Loader2 className="h-4 w-4 animate-spin text-amber-400" aria-hidden="true" /> {t.calculando}
        </p>
      )}

      {isError && (
        <div role="alert" className="my-4 rounded-sm border border-red-500/40 bg-red-500/5 p-4">
          <p className="flex items-center gap-2 text-[14px] text-red-300"><AlertTriangle className="h-4 w-4" aria-hidden="true" /> {t.fallo}</p>
          <p className="mt-1 break-all font-mono text-[11px] text-red-300/80">{String(error?.message || error)}</p>
          <button onClick={refetch} className="mt-3 rounded-sm border border-red-500/40 px-3 py-1.5 text-[13px] text-red-200 hover:bg-red-500/10">{t.reintentar}</button>
        </div>
      )}

      {!isPending && !isError && payload && (
        <>
          {fuente === 'cgi_imo' && payload.coverage && (
            <p data-testid={MARXIAN.coverageNote} className="mb-4 rounded-sm border border-amber-500/40 bg-amber-500/5 px-3 py-2 text-[13px] text-amber-200">
              {rellenar(t.parcial, { x: payload.coverage.trimestres_cgi, y: payload.coverage.trimestres_periodo })}
            </p>
          )}

          <div className="mb-5 grid grid-cols-1 gap-3 md:grid-cols-2 xl:grid-cols-4">
            {payload.kpis.map((k) => <Tarjeta key={k.key} k={rotularKpi(k, payload, idioma)} t={t} />)}
          </div>

          <div className="mb-5 grid grid-cols-1 gap-4 xl:grid-cols-[2fr_3fr]">
            <Card className="min-w-0 border-border bg-card/40">
              <Titulo icono={Factory} color="text-cyan-400" t={t} bajada={t.faltan.bajada}>{t.faltan.titulo}</Titulo>
              <CardContent className="space-y-3 pt-0 text-[13px] leading-relaxed text-slate-300">
                {t.faltan.parrafos.map((x) => <p key={x}>{x}</p>)}
              </CardContent>
            </Card>

            <Card id={ANCLAS.reparto} className="min-w-0 scroll-mt-48 xl:scroll-mt-32 border-border bg-card/40">
              <Titulo icono={Scale} color="text-amber-400" t={t} ayuda={convencional ? tip(t.tabla.tip) : null}
                bajada={fuente === 'fiscal' ? t.tabla.bajadaSin : t.tabla.bajada}>
                {fuente === 'fiscal' ? t.tabla.tituloSin : t.tabla.titulo}
              </Titulo>
              <CardContent className="pt-0">
                {convencional ? <ConventionalTable matrix={payload.matrix} t={t.tabla} idioma={idioma} />
                  : <p className="py-6 text-[13px] text-slate-300">{fuente === 'fiscal' ? t.tabla.sinSerie : t.tabla.sinDatos}</p>}
              </CardContent>
            </Card>
          </div>

          <Card id={ANCLAS.ejercito} className="mb-5 scroll-mt-48 xl:scroll-mt-32 border-border bg-card/40">
            <Titulo icono={Users} color="text-red-400" t={t} ayuda={tip(t.ejercito.tip)} bajada={conEph ? t.ejercito.conEph : t.ejercito.sinEph}>{t.ejercito.titulo}</Titulo>
            <CardContent className="pt-0"><ReserveArmyChart data={payload.reserveArmy} t={t.ejercito} idioma={idioma} /></CardContent>
          </Card>

          <p className="rounded-sm border border-border/60 bg-black/20 px-3 py-2 text-[12px] leading-relaxed text-slate-400">{t.metodo[fuente]}</p>
        </>
      )}

      <div className="mt-10 space-y-10"><Participacion2024 /><Cuenta2023 /></div>
    </div>
  )
}
