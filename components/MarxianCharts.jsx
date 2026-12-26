'use client'

// Tabla y gráfico de «Cuentas marxistas». Datos: payload de /api/python?app=b. Textos: lib/textos/cuentas.js.

import { ResponsiveContainer, AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ReferenceLine } from 'recharts'
import { numero, rellenar, trimestre } from '@/lib/formato-numeros'
import { celda, unidad } from '@/lib/rotular-cuentas'

const tooltipStyle = { background: '#0a0e1a', border: '1px solid #334155', fontFamily: 'JetBrains Mono', fontSize: 11 }
const axisTick = { fontSize: 10, fontFamily: 'JetBrains Mono' }

// Las columnas vienen del payload (matrix.columns); las siglas son las del INDEC en los dos idiomas.
export function ConventionalTable({ matrix, t, idioma }) {
  const rows = matrix?.rows || []
  const cols = matrix?.columns || []
  return (
    <div>
      <div className="max-h-[360px] overflow-auto">
        <table className="w-full border-collapse font-mono text-[11px]">
          <thead className="sticky top-0 z-10 bg-[#0a0e1a]">
            <tr className="tracking-wider text-muted-foreground">
              {cols.map((c) => (
                <th key={c.key} className={`${c.key === 'q' ? 'pr-2 text-left' : 'px-2 text-right'} border-b border-border/60 py-1.5`}>
                  {c.key === 'q' ? t.trimestre : c.label}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {rows.map((r) => (
              <tr key={r.q} className="transition-colors hover:bg-muted/20">
                {cols.map((c) => (
                  <td key={c.key} className={`${c.key === 'q' ? 'whitespace-nowrap pr-2 text-slate-200' : 'tabular whitespace-nowrap px-2 text-right text-slate-300'} py-1`}>
                    {celda(c, r, idioma)}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p className="mt-2 text-[12px] leading-relaxed text-slate-400">{rellenar(t.nota, { unidad: unidad(matrix.unit, idioma) })}</p>
    </div>
  )
}

export function ReserveArmyChart({ data, t, idioma }) {
  const rows = (data || []).map((r) => ({ ...r, q: trimestre(r.q, idioma) }))
  return (
    <ResponsiveContainer width="100%" height={300}>
      <AreaChart data={rows} margin={{ top: 16, right: 16, left: 0, bottom: 0 }}>
        <defs>
          <linearGradient id="gradRA" x1="0" y1="0" x2="0" y2="1">
            <stop offset="5%" stopColor="#f6465d" stopOpacity={0.55} />
            <stop offset="95%" stopColor="#f6465d" stopOpacity={0} />
          </linearGradient>
        </defs>
        <CartesianGrid stroke="#1e293b" strokeDasharray="2 4" />
        <XAxis dataKey="q" stroke="#64748b" tick={axisTick} minTickGap={36} />
        <YAxis stroke="#64748b" tick={axisTick} domain={['auto', 'auto']} />
        <Tooltip contentStyle={tooltipStyle} formatter={(v) => [numero(v, idioma, 1), t.indice]} />
        <ReferenceLine y={100} stroke="#64748b" strokeDasharray="3 3"
          label={{ value: t.base, position: 'insideBottomRight', fill: '#94a3b8', fontSize: 10, fontFamily: 'JetBrains Mono' }} />
        <Area type="linear" isAnimationActive={false} dataKey="value" name={t.indice} stroke="#f6465d" strokeWidth={2} fill="url(#gradRA)" />
      </AreaChart>
    </ResponsiveContainer>
  )
}
