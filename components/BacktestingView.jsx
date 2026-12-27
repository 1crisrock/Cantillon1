'use client'

// «Chequeos»: reúne las validaciones. Arriba, la cuenta marxista de 2023 y lo que falta (components/ChequeosMarxista.jsx). Abajo, corre el motor de la cuenta convencional
// (scripts/audit_2024q1.py, C8) con GET /api/backtest?quarter=YYYY-Qn&lang=es|en y muestra el registro, el resumen y cada control. c, v, s y sus cocientes llegan nulos («no disponible»).
// Textos: lib/textos/controles.js.

import { useEffect, useRef, useState } from 'react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Loader2, AlertTriangle, Play, ShieldCheck, Terminal } from 'lucide-react'
import ChequeosMarxista from '@/components/ChequeosMarxista'
import { useDashboard } from '@/lib/dashboard-context'
import { BACKTESTING } from '@/lib/constants/testIds'
import { numero, porcentaje, rellenar, trimestre } from '@/lib/formato-numeros'
import { TEXTOS_CONTROLES } from '@/lib/textos/controles'

// Trimestres de la capa convencional: los del archivo congelado, 2016-Q1 a 2026-Q2 (spec/cuenta_referencia_2024T1.yaml).
const QUARTERS = Array.from({ length: 42 }, (_, i) => `${2016 + Math.floor(i / 4)}-Q${(i % 4) + 1}`)

const VERDE = 'border-emerald-500/40 text-emerald-300 bg-emerald-500/10'
const ROJO = 'border-red-500/40 text-red-300 bg-red-500/10'
const AMARILLO = 'border-amber-500/40 text-amber-300 bg-amber-500/10'
const GRIS = 'border-slate-500/40 text-slate-300 bg-slate-500/5'
const COLOR_RESULTADO = { ok: VERDE, fail: ROJO, warn: AMARILLO }
const COLOR_ESTADO = { publicado: 'text-emerald-300', calculado: 'text-emerald-300', parcial: 'text-emerald-300', bloqueado: 'text-red-300', escenario: 'text-sky-300', no_disponible: 'text-slate-400', sin_datos: 'text-red-300' }

function Titulo({ icono: Icono, color, bajada, children }) {
  return (
    <CardHeader className="pb-2">
      <div className="flex items-center gap-2">
        <Icono className={`h-4 w-4 ${color}`} aria-hidden="true" />
        <CardTitle className="font-mono text-[14px] tracking-wide text-amber-300">{children}</CardTitle>
      </div>
      <p className="text-[12px] text-slate-400">{bajada}</p>
    </CardHeader>
  )
}

export default function BacktestingView() {
  const { idioma } = useDashboard()
  const t = TEXTOS_CONTROLES[idioma]
  const [quarter, setQuarter] = useState('2024-Q1')
  const [result, setResult] = useState(null)
  const [error, setError] = useState(null)
  const [isRunning, setIsRunning] = useState(false)
  const [visibleLines, setVisibleLines] = useState([])
  const consoleRef = useRef(null)
  const timerRef = useRef(null)

  // Progressive line-by-line print of the audit log (terminal feel).
  // The updater is pure (derived only from prev) so React StrictMode's
  // double-invocation cannot skip lines; the interval is cleared by a
  // separate effect once every line is visible.
  useEffect(() => {
    if (timerRef.current) {
      clearInterval(timerRef.current)
      timerRef.current = null
    }
    if (!result?.log?.length) {
      setVisibleLines([])
      return
    }
    const lines = result.log
    setVisibleLines([lines[0]])
    if (lines.length > 1) {
      timerRef.current = setInterval(() => {
        setVisibleLines((prev) =>
          prev.length < lines.length ? lines.slice(0, prev.length + 1) : prev,
        )
      }, 220)
    }
    return () => {
      if (timerRef.current) {
        clearInterval(timerRef.current)
        timerRef.current = null
      }
    }
  }, [result])

  useEffect(() => {
    if (result?.log?.length && visibleLines.length >= result.log.length && timerRef.current) {
      clearInterval(timerRef.current)
      timerRef.current = null
    }
  }, [visibleLines, result])

  useEffect(() => {
    const el = consoleRef.current
    if (el) el.scrollTop = el.scrollHeight
  }, [visibleLines])

  const runAudit = async () => {
    setIsRunning(true); setError(null); setResult(null); setVisibleLines([])
    try {
      const res = await fetch(`/api/backtest?quarter=${encodeURIComponent(quarter)}&lang=${idioma}`, { cache: 'no-store' })
      const data = await res.json().catch(() => null)
      if (!data || (!res.ok && data.status !== 'error')) throw new Error(`HTTP ${res.status}`)
      if (data.status === 'error') setError(data.error || data.message || `HTTP ${res.status}`)
      else setResult(data)
    } catch (e) {
      setError(String(e?.message || e))
    } finally {
      setIsRunning(false)
    }
  }

  const m = result?.metrics
  const checks = result?.checks || []
  const q = trimestre(result?.quarter || quarter, idioma)
  // El estado de cada fila viene del payload (`estados`, C9); acá no se infiere.
  const fila = (clave, metrica, valor, origen) => ({ clave, valor, origen: rellenar(t.origenes[origen], { q }), estado: result?.estados?.[metrica] || 'sin_datos' })
  const fraccion = (x) => porcentaje(x === null || x === undefined ? x : x * 100, idioma, 2)
  const filas = result ? [
    fila('rta', 'rta', numero(m.rta, idioma), 'indec'),
    fila('imb', 'imb', numero(m.imb, idioma), 'indec'),
    fila('ebe', 'ebe', numero(m.ebe, idioma), 'indec'),
    fila('otros', 'otros_imp', numero(m.otros_imp, idioma), 'indec'),
    fila('part', 'participacion_salarial', fraccion(m.participacion_salarial), 'cociente'),
    fila('ajust', 'participacion_ajustada', fraccion(m.participacion_ajustada), result.estados?.participacion_ajustada === 'no_disponible' ? 'solo2024' : 'ramas'),
    // Fuera de 2024-T1 no hay escenarios α (ficha Q9): alcanza con la fila anterior.
    ...['participacion_alfa_0', 'participacion_alfa_05', 'participacion_alfa_1']
      .filter((k) => m[k] !== null).map((k) => fila(k, k, fraccion(m[k]), 'escenario')),
    fila('ebe_rta', 'ebe_rta', numero(m.ebe_rta, idioma, 4), 'cociente'),
    fila('cvs', 'c', '—', 'requiere'),
  ] : []
  const insignia = isRunning ? 'corriendo' : !result ? 'inicial' : result.status === 'ok' ? 'ok' : 'falla'

  return (
    <div className="container mx-auto px-4 py-6">
      <p className="mb-1 font-mono text-[12px] text-amber-400/90">{t.pagina.antetitulo}</p>
      <h1 className="mb-2 font-mono text-[24px] font-bold tracking-wide text-amber-300">{t.pagina.titulo}</h1>
      <p className="mb-6 max-w-3xl text-[14px] leading-relaxed text-slate-300">{t.pagina.intro}</p>

      <ChequeosMarxista />

      <p className="mb-1 font-mono text-[12px] text-amber-400/90">{t.antetitulo}</p>
      <div className="mb-2 flex flex-wrap items-center justify-between gap-3">
        <h2 className="font-mono text-[18px] font-bold tracking-wide text-amber-300">{t.titulo}</h2>
        <span data-testid={BACKTESTING.statusBadge} data-status={insignia} role="status"
          className={`rounded-sm border px-2 py-1 text-[12px] ${{ ok: VERDE, falla: ROJO, corriendo: AMARILLO, inicial: GRIS }[insignia]}`}>{t.insignia[insignia]}</span>
      </div>
      <p className="mb-6 max-w-3xl text-[14px] leading-relaxed text-slate-300">{t.intro}</p>

      <Card className="mb-5 border-border bg-card/40">
        <CardContent className="flex flex-wrap items-end gap-3 py-4">
          <div className="flex flex-col gap-1">
            <label htmlFor="backtest-quarter" className="text-[12px] text-slate-300">{t.trimestre}</label>
            <select id="backtest-quarter" data-testid={BACKTESTING.quarterSelect} value={quarter} disabled={isRunning}
              onChange={(e) => setQuarter(e.target.value)}
              className="h-10 min-w-[9rem] rounded-sm border border-border bg-[#0a0e1a] px-2 font-mono text-[13px] text-slate-100 focus:border-amber-500/50 focus:outline-none disabled:opacity-50">
              {QUARTERS.map((x) => <option key={x} value={x}>{trimestre(x, idioma)}</option>)}
            </select>
          </div>
          <button type="button" data-testid={BACKTESTING.runButton} onClick={runAudit} disabled={isRunning}
            className="inline-flex h-10 items-center gap-2 rounded-sm border border-amber-500/40 bg-amber-500/15 px-4 text-[14px] text-amber-300 hover:bg-amber-500/25 disabled:cursor-not-allowed disabled:opacity-50">
            {isRunning ? <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" /> : <Play className="h-4 w-4" aria-hidden="true" />}
            {t.ejecutar}
          </button>
        </CardContent>
      </Card>

      {error && (
        <div data-testid={BACKTESTING.errorPanel} role="alert" className="mb-5 rounded-sm border border-red-500/40 bg-red-500/5 p-4">
          <p className="flex items-center gap-2 text-[14px] text-red-300"><AlertTriangle className="h-4 w-4" aria-hidden="true" /> {t.fallo}</p>
          <p className="mt-1 break-all font-mono text-[11px] text-red-300/80">{error}</p>
        </div>
      )}
      {isRunning && <p className="py-6 text-[14px] text-slate-300">{rellenar(t.corriendo, { q })}</p>}

      {result && (
        <>
          <div className="mb-5 grid grid-cols-1 gap-4 xl:grid-cols-2">
            <Card className="min-w-0 border-border bg-card/40" data-testid={BACKTESTING.summaryTable}>
              <Titulo icono={ShieldCheck} color="text-amber-400" bajada={rellenar(t.resumenBajada, { q, condicion: t.condicion[result.condicion] })}>{t.resumen}</Titulo>
              <CardContent className="overflow-x-auto pt-0">
                <table className="w-full text-[13px]">
                  <thead>
                    <tr className="border-b border-border/60 text-left text-[12px] text-slate-400">
                      {t.columnas.map((c, i) => <th key={c} className={`px-2 py-1.5 font-normal first:pl-0 ${i === 1 ? 'text-right' : ''}`}>{c}</th>)}
                    </tr>
                  </thead>
                  <tbody>
                    {filas.map((f) => (
                      <tr key={f.clave} className="border-b border-border/40">
                        <td className="py-2 pr-2 text-slate-200">{t.filas[f.clave]}</td>
                        <td data-testid={`${BACKTESTING.rowValue}-${f.clave}`} className={`tabular whitespace-nowrap px-2 py-2 text-right font-mono ${COLOR_ESTADO[f.estado]}`}>{f.valor}</td>
                        <td className="px-2 py-2 text-[12px] text-slate-400">{f.origen}</td>
                        <td className={`px-2 py-2 text-[12px] ${COLOR_ESTADO[f.estado]}`}>{rellenar(t.estados[f.estado], { x: porcentaje(m.cobertura_pct, idioma, 0) })}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
                <p className="mt-3 text-[12px] leading-relaxed text-slate-400">
                  {rellenar(t.pieResumen, { x: numero(m.identity_residual, idioma), y: porcentaje(m.identity_pct, idioma, 6) })}
                </p>
              </CardContent>
            </Card>

            <Card className="min-w-0 border-border bg-card/40">
              <Titulo icono={ShieldCheck} color="text-emerald-400" bajada={rellenar(t.controlesBajada, { x: checks.filter((c) => c.status === 'ok').length, y: checks.length })}>{t.controles}</Titulo>
              <CardContent className="pt-0">
                <ul data-testid={BACKTESTING.checksList} className="space-y-2">
                  {checks.map((c) => (
                    <li key={c.id} className="flex items-start justify-between gap-3 rounded-sm border border-border/40 bg-black/20 px-3 py-2">
                      <div className="min-w-0 break-words">
                        <p className="text-[13px] text-slate-200">{c.label}</p>
                        <p className="text-[12px] text-slate-400">{rellenar(t.esperado, { x: String(c.expected), y: String(c.actual) })}{c.detail ? ` · ${c.detail}` : ''}</p>
                      </div>
                      <span className={`shrink-0 rounded-sm border px-1.5 py-0.5 text-[11px] ${COLOR_RESULTADO[c.status]}`}>{t.resultado[c.status]}</span>
                    </li>
                  ))}
                </ul>
              </CardContent>
            </Card>
          </div>

          <Card className="mb-5 border-border bg-card/40">
            <Titulo icono={Terminal} color="text-emerald-400" bajada={t.registroBajada}>{t.registro}</Titulo>
            <CardContent className="pt-0">
              <div ref={consoleRef} data-testid={BACKTESTING.console}
                className="h-56 overflow-y-auto whitespace-pre-wrap break-words rounded-sm bg-slate-900 p-3 font-mono text-[12px] leading-relaxed text-emerald-400">
                {visibleLines.map((line, i) => (
                  <div key={i} className={/FAIL|ERROR/.test(line) ? 'text-red-400' : undefined}>
                    <span className="select-none text-emerald-600">$ </span>{line}
                  </div>
                ))}
                {visibleLines.length > 0 && visibleLines.length === result.log?.length && (
                  <div className="text-emerald-600">$ {rellenar(t.fin, { x: result.status })}</div>
                )}
              </div>
            </CardContent>
          </Card>

          <p className="rounded-sm border border-border/60 bg-black/20 px-3 py-2 text-[12px] leading-relaxed text-slate-400">{t.nota}</p>
        </>
      )}
    </div>
  )
}
