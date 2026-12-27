'use client'

// Participación laboral ajustada de 2024-T1, con el motor validado (fichas D1a, COB y VAL). Lee /api/python?app=cuenta; no calcula nada.
// Textos: lib/textos/participacion2024.js.

import { useQuery } from '@tanstack/react-query'
import { useDashboard } from '@/lib/dashboard-context'
import { ANCLAS } from '@/lib/anclas'
import { MARXIAN } from '@/lib/constants/testIds'
import { numero, porcentaje, rellenar } from '@/lib/formato-numeros'
import { TEXTOS_PARTICIPACION_2024 } from '@/lib/textos/participacion2024'

const FICHAS = 'https://github.com/1crisrock/Cantillon1/blob/main/docs/hito_a/decisiones/'

async function leer() {
  const r = await fetch('/api/python?app=cuenta')
  if (!r.ok) throw new Error(`HTTP ${r.status}`)
  return (await r.json()).payload.participacion
}

export default function Participacion2024() {
  const { idioma } = useDashboard()
  const t = TEXTOS_PARTICIPACION_2024[idioma]
  const { data: d, isPending } = useQuery({ queryKey: ['participacion-2024t1'], queryFn: leer, staleTime: Infinity, retry: 1 })
  const pct = (x) => porcentaje(x, idioma, 1)
  const valores = d && {
    x: numero(d.ingreso_mixto_trabajo_billones, idioma, 1), y: numero(d.ingreso_mixto_billones, idioma, 1),
    cobertura: porcentaje(d.cobertura_pct, idioma, 0), sin: pct(d.sin_ingreso_mixto_pct),
  }

  return (
    <section id={ANCLAS.ajustada} data-testid={MARXIAN.share2024} data-status={isPending ? 'cargando' : d ? d.validacion : 'no_disponible'}
      className="scroll-mt-48 xl:scroll-mt-32 rounded-sm border border-emerald-500/40 bg-card/40 p-4 sm:p-5">
      <div className="mb-2 flex flex-wrap items-center gap-3">
        <h2 className="font-mono text-[18px] font-bold tracking-wide text-amber-300">{t.titulo}</h2>
        {d && <span className="rounded-sm border border-emerald-500/50 bg-emerald-500/10 px-2 py-0.5 text-[12px] text-emerald-300">{t.insignia}</span>}
      </div>
      <p className="mb-4 max-w-4xl text-[14px] leading-relaxed text-slate-300">{t.intro}</p>

      {isPending && <p role="status" className="py-4 text-[14px] text-slate-300">{t.cargando}</p>}
      {!isPending && !d && <p role="alert" className="py-4 text-[14px] text-slate-300">{t.sinValores}</p>}

      {d && (
        <>
          <dl className="mb-4 grid max-w-4xl grid-cols-1 gap-3 sm:grid-cols-2">
            {[['salarial', d.participacion_salarial_pct], ['ajustada', d.participacion_ajustada_pct]].map(([k, x]) => (
              <div key={k} className="rounded-sm border border-border bg-black/20 p-3">
                <dt className="text-[13px] text-slate-300">{t.medidas[k][0]}</dt>
                <dd className="mt-1">
                  <span className="tabular font-mono text-[22px] font-bold text-slate-100">{pct(x)}</span>
                  <p className="mt-1 text-[12px] leading-snug text-slate-400">{t.medidas[k][1]}</p>
                </dd>
              </div>
            ))}
          </dl>
          <div className="max-w-4xl space-y-2 text-[14px] leading-relaxed text-slate-300">
            {t.parrafos.map((x) => <p key={x}>{rellenar(x, valores)}</p>)}
          </div>

          <h3 className="mt-6 font-mono text-[15px] font-bold tracking-wide text-amber-300">{t.sensibilidad.titulo}</h3>
          <p className="mt-0.5 max-w-4xl text-[13px] text-slate-300">{t.sensibilidad.bajada}</p>
          <table className="mt-2 w-full max-w-4xl text-[13px]" data-testid={MARXIAN.share2024Sensitivity}>
            <thead>
              <tr className="border-b border-border/60 text-left text-[12px] text-slate-400">
                {t.sensibilidad.columnas.map((c, i) => <th key={c} className={`py-1.5 pr-2 font-normal ${i ? 'text-right' : ''}`}>{c}</th>)}
              </tr>
            </thead>
            <tbody>
              <tr className="border-b border-border/40 font-bold text-slate-100">
                <td className="py-2 pr-3">{t.sensibilidad.metodo}</td>
                <td className="tabular whitespace-nowrap py-2 text-right font-mono">{pct(d.participacion_ajustada_pct)}</td>
              </tr>
              {d.sensibilidad.map((x) => (
                <tr key={x.alfa} className="border-b border-border/40 text-slate-200">
                  <td className="py-2 pr-3">{t.sensibilidad.lista[String(x.alfa)]}</td>
                  <td className="tabular whitespace-nowrap py-2 text-right font-mono text-slate-300">{pct(x.pct)}</td>
                </tr>
              ))}
            </tbody>
          </table>
          <p className="mt-4 max-w-4xl text-[12px] leading-relaxed text-slate-400">
            {t.nota}{' '}
            {[['D1a_reparto_ingreso_mixto.md', t.fichas[0]], ['VAL_motor_convencional_2024T1.md', t.fichas[1]]].map(([f, nombre], i) => (
              <span key={f}>{i > 0 && ' · '}<a href={FICHAS + f} target="_blank" rel="noopener noreferrer"
                className="text-amber-300 underline underline-offset-2 hover:text-amber-200">{nombre}</a></span>
            ))}
          </p>
        </>
      )}
    </section>
  )
}
