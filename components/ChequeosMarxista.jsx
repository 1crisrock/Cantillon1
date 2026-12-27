'use client'

// Validaciones de la cuenta marxista de 2023 y lista de lo que falta. Lee GET /api/chequeos (python/cuenta/chequeos.py), que
// informa si cada control pasa y no trae los valores de c, v ni s. Textos: lib/textos/controles.js.

import { useQuery } from '@tanstack/react-query'
import { Check, Clock, X } from 'lucide-react'
import { useDashboard } from '@/lib/dashboard-context'
import { BACKTESTING } from '@/lib/constants/testIds'
import { numero, porcentaje, rellenar } from '@/lib/formato-numeros'
import { TEXTOS_CONTROLES } from '@/lib/textos/controles'

const VERDE = 'border-emerald-500/40 text-emerald-300 bg-emerald-500/10'
const ROJO = 'border-red-500/40 text-red-300 bg-red-500/10'
const AMARILLO = 'border-amber-500/40 text-amber-300 bg-amber-500/10'
const COLOR = { ok: VERDE, falla: ROJO, error: ROJO, cargando: AMARILLO }

function Fila({ icono: Icono, color, titulo, texto, medida, resultado }) {
  return (
    <li className="flex items-start justify-between gap-3 rounded-sm border border-border/40 bg-black/20 px-3 py-2">
      <div className="min-w-0 break-words">
        <p className="text-[14px] text-slate-200">{titulo}</p>
        <p className="mt-0.5 text-[13px] leading-relaxed text-slate-400">{texto}</p>
        {medida && <p className="tabular mt-1 font-mono text-[12px] text-slate-400">{medida}</p>}
      </div>
      <span className={`inline-flex shrink-0 items-center gap-1 rounded-sm border px-1.5 py-0.5 text-[12px] ${color}`}>
        <Icono className="h-3 w-3" aria-hidden="true" /> {resultado}
      </span>
    </li>
  )
}

export default function ChequeosMarxista() {
  const { idioma } = useDashboard()
  const { marxista: t, pendientes: p, resultado } = TEXTOS_CONTROLES[idioma]
  const { data, isPending } = useQuery({
    queryKey: ['chequeos'],
    queryFn: async () => (await fetch('/api/chequeos')).json(),
    staleTime: Infinity, retry: 1,
  })
  const estado = isPending ? 'cargando' : ['ok', 'falla'].includes(data?.estado) ? data.estado : 'error'
  const valor = (c, x) => (c.tipo === 'pct' ? porcentaje(x, idioma, 1) : numero(x, idioma, 2, 0))

  return (
    <div className="mb-10 grid grid-cols-1 gap-6 xl:grid-cols-3">
      <section className="min-w-0 xl:col-span-2" data-testid={BACKTESTING.marxistaPanel}>
        <div className="mb-1 flex flex-wrap items-center justify-between gap-3">
          <h2 className="font-mono text-[18px] font-bold tracking-wide text-amber-300">{t.titulo}</h2>
          <span data-testid={BACKTESTING.marxistaBadge} data-status={estado} role="status"
            className={`rounded-sm border px-2 py-1 text-[12px] ${COLOR[estado]}`}>{t.insignia[estado]}</span>
        </div>
        <p className="mb-3 max-w-3xl text-[14px] leading-relaxed text-slate-300">{t.bajada}</p>
        {estado === 'cargando' && <p className="py-4 text-[14px] text-slate-300">{t.cargando}</p>}
        {estado === 'error' && <p role="alert" className="py-4 text-[14px] text-red-300">{t.error}</p>}
        <ul className="space-y-2" data-testid={BACKTESTING.marxistaList}>
          {(data?.controles || []).map((c) => (
            <Fila key={c.id} icono={c.estado === 'ok' ? Check : X} color={COLOR[c.estado]} titulo={t.controles[c.id][0]} texto={t.controles[c.id][1]}
              medida={rellenar(t.diferencia[c.tipo], { x: valor(c, c.diferencia), y: valor(c, c.tolerancia) })}
              resultado={resultado[c.estado === 'ok' ? 'ok' : 'fail']} />
          ))}
        </ul>
        {estado !== 'cargando' && <p className="mt-3 max-w-3xl text-[13px] leading-relaxed text-slate-400">{t.limite}</p>}
      </section>

      <section className="min-w-0">
        <h2 className="mb-1 font-mono text-[18px] font-bold tracking-wide text-amber-300">{p.titulo}</h2>
        <p className="mb-3 text-[14px] leading-relaxed text-slate-300">{p.bajada}</p>
        <ul className="space-y-2" data-testid={BACKTESTING.pendingList}>
          {(data?.pendientes || []).map((x) => (
            <Fila key={x.id} icono={Clock} color={AMARILLO} titulo={p.lista[x.id][0]} texto={p.lista[x.id][1]} resultado={p.estado} />
          ))}
        </ul>
      </section>
    </div>
  )
}
