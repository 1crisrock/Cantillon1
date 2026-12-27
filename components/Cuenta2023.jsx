'use client'

// c, v, s y tasa de plusvalía de 2023, experimentales (ficha PUB). Lee GET /api/cuenta-2023; no calcula nada.
// El rango según el criterio se muestra siempre junto a la tasa. Textos: lib/textos/cuenta2023.js.

import { useQuery } from '@tanstack/react-query'
import { AlertTriangle } from 'lucide-react'
import VistaLink from '@/components/VistaLink'
import { useDashboard } from '@/lib/dashboard-context'
import { ANCLAS } from '@/lib/anclas'
import { MARXIAN } from '@/lib/constants/testIds'
import { numero, porcentaje, rellenar } from '@/lib/formato-numeros'
import { TEXTOS_CUENTA_2023 } from '@/lib/textos/cuenta2023'

// Publicaciones de cada método (ficha MT).
const FUENTES = {
  shaikh_tonak: 'https://github.com/1crisrock/Cantillon1/blob/main/docs/hito_a/decisiones/ST_base_teorica_shaikh_tonak.md',
  maito: 'https://www.aacademica.org/esteban.maito/7.pdf',
  inigo_carrera: 'https://bibliotecadigital.economicas.uba.ar/bitstreams/586d99c7-7b00-426c-a068-2a20e481f374/download',
}

// Publicaciones que usa la tasa de ganancia de la industria (ficha TG).
const FUENTES_GANANCIA = [
  ['Kejsefman, Maito (2022)', 'https://www.argentina.gob.ar/sites/default/files/2021/09/dt_11_-_tendencias_de_la_inversion_en_la_industria_argentina.pdf'],
  ['Caligaris, Fitzsimons, Guevara, Starosta (2025)', FUENTES.inigo_carrera],
]

function Tabla({ titulo, bajada, columnas, testId, children, nota }) {
  return (
    <div className="min-w-0">
      <h3 className="font-mono text-[15px] font-bold tracking-wide text-amber-300">{titulo}</h3>
      {bajada && <p className="mt-0.5 text-[13px] text-slate-300">{bajada}</p>}
      <table className="mt-2 w-full text-[13px]" data-testid={testId}>
        <thead>
          <tr className="border-b border-border/60 text-left text-[12px] text-slate-400">
            {columnas.map((c, i) => <th key={c} className={`py-1.5 pr-2 font-normal ${i ? 'text-right' : ''}`}>{c}</th>)}
          </tr>
        </thead>
        <tbody>{children}</tbody>
      </table>
      {nota && <p className="mt-2 text-[12px] text-slate-400">{nota}</p>}
    </div>
  )
}

export default function Cuenta2023() {
  const { idioma } = useDashboard()
  const t = TEXTOS_CUENTA_2023[idioma]
  const { data, isPending } = useQuery({
    queryKey: ['cuenta-2023'], queryFn: async () => (await fetch('/api/cuenta-2023')).json(), staleTime: Infinity, retry: 1,
  })
  const listo = data?.estado === 'experimental'
  const pct = (x) => porcentaje(x, idioma, 0)
  const tasas = listo ? [data.tasa_plusvalia_pct, ...data.variantes.map((x) => x.tasa_plusvalia_pct)] : []
  const rango = { min: pct(Math.min(...tasas)), max: pct(Math.max(...tasas)) }
  const celda = 'tabular whitespace-nowrap py-2 text-right font-mono'

  return (
    <section id={ANCLAS.cvs} data-testid={MARXIAN.account2023} data-status={isPending ? 'cargando' : listo ? 'experimental' : 'no_disponible'}
      className="mb-10 scroll-mt-48 xl:scroll-mt-32 rounded-sm border border-orange-500/40 bg-card/40 p-4 sm:p-5">
      <div className="mb-2 flex flex-wrap items-center gap-3">
        <h2 className="font-mono text-[18px] font-bold tracking-wide text-amber-300">{t.titulo}</h2>
        <span className="rounded-sm border border-orange-500/50 bg-orange-500/10 px-2 py-0.5 text-[12px] text-orange-300">{t.insignia}</span>
      </div>
      <p className="mb-4 flex max-w-4xl gap-2 text-[13px] leading-relaxed text-orange-200">
        <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0" aria-hidden="true" />
        <span>{t.aviso} <VistaLink vista="backtest" className="underline underline-offset-2 hover:text-orange-100">{t.chequeos}</VistaLink></span>
      </p>

      {isPending && <p role="status" className="py-4 text-[14px] text-slate-300">{t.cargando}</p>}
      {!isPending && !listo && <p role="alert" className="py-4 text-[14px] text-slate-300">{t.sinValores}</p>}

      {listo && (
        <>
          <dl className="mb-3 grid grid-cols-1 gap-3 sm:grid-cols-2 xl:grid-cols-4">
            {['c', 'v', 's', 'tasa'].map((k) => (
              <div key={k} className="rounded-sm border border-border bg-black/20 p-3">
                <dt className="text-[13px] text-slate-300">{t.variables[k][0]}</dt>
                <dd className="mt-1">
                  <span className="tabular font-mono text-[22px] font-bold text-slate-100">
                    {k === 'tasa' ? `≈ ${pct(data.tasa_plusvalia_pct)}` : numero(data[k], idioma, 1)}
                  </span>
                  {k !== 'tasa' && <span className="ml-1.5 text-[12px] text-slate-400">{t.unidad}</span>}
                  <p className="mt-1 text-[12px] leading-snug text-slate-400">
                    {rellenar(t.variables[k][1], { ...rango, x: numero(data.tasa_plusvalia_pct / 100, idioma, 1) })}
                  </p>
                </dd>
              </div>
            ))}
          </dl>
          <p className="mb-6 max-w-4xl text-[14px] leading-relaxed text-slate-300">{t.lectura}</p>

          <div className="grid grid-cols-1 gap-8 xl:grid-cols-2">
            <Tabla titulo={t.renglones.titulo} columnas={t.renglones.columnas} nota={t.renglones.nota} testId={MARXIAN.account2023Lines}>
              {data.renglones.map((x) => (
                <tr key={x.id} className="border-b border-border/40 align-top">
                  <td className="py-2 pr-3 text-slate-200">{t.renglones.lista[x.id]}</td>
                  <td className={`${celda} pr-3 text-slate-200`}>{numero(x.billones, idioma, 1)}</td>
                  <td className={`${celda} text-slate-300`}>{pct(x.pct_s)}</td>
                </tr>
              ))}
            </Tabla>
            <Tabla titulo={t.variantes.titulo} columnas={t.variantes.columnas} testId={MARXIAN.account2023Variants}
              bajada={rellenar(t.variantes.bajada, rango)}>
              <tr className="border-b border-border/40 align-top">
                <td className="py-2 pr-3 font-bold text-slate-100">{t.variantes.base}</td>
                <td className={`${celda} font-bold text-slate-100`}>{pct(data.tasa_plusvalia_pct)}</td>
              </tr>
              {data.variantes.map((x) => (
                <tr key={x.id} className="border-b border-border/40 align-top">
                  <td className="py-2 pr-3 text-slate-200">{t.variantes.lista[x.id]}</td>
                  <td className={`${celda} text-slate-300`}>{pct(x.tasa_plusvalia_pct)}</td>
                </tr>
              ))}
            </Tabla>
          </div>
          <div className="mt-8 xl:max-w-4xl">
            <Tabla titulo={t.ramas.titulo} bajada={t.ramas.bajada} columnas={t.ramas.columnas} nota={t.ramas.nota} testId={MARXIAN.account2023Industries}>
              {data.ramas.map((x) => {
                const ver = ([a, b]) => (x.rango ? rellenar(t.ramas.rango, { x: numero(a, idioma, 0), y: numero(b, idioma, 0) }) : numero(a, idioma, 1))
                const [nombre, aviso] = t.ramas.lista[x.id]
                return (
                  <tr key={x.id} className="border-b border-border/40 align-top">
                    <td className="py-2 pr-3 text-slate-200">{nombre}{aviso && <span className="block text-[12px] text-slate-400">{aviso}</span>}</td>
                    <td className={`${celda} pr-3 text-slate-100`}>{ver(x.por_peso_de_v)}</td>
                    <td className={`${celda} text-slate-300`}>{ver(x.billones)}</td>
                  </tr>
                )
              })}
            </Tabla>
          </div>
          <div id={ANCLAS.metodos} className="mt-8 scroll-mt-48 xl:scroll-mt-32 xl:max-w-4xl">
            <Tabla titulo={t.metodos.titulo} bajada={t.metodos.bajada} columnas={t.metodos.columnas} nota={t.metodos.nota} testId={MARXIAN.account2023Methods}>
              {data.metodos.map((x) => {
                const [nombre, regla, pregunta, fuente] = t.metodos.lista[x.id]
                return (
                  <tr key={x.id} className="border-b border-border/40 align-top">
                    <td className="py-2 pr-3 text-slate-200">
                      {nombre}
                      <span className="block text-[12px] text-slate-400">{regla}</span>
                      <span className="block text-[12px] text-slate-400">{pregunta}</span>
                      <a href={FUENTES[x.id]} target="_blank" rel="noopener noreferrer"
                        className="text-[12px] text-amber-300 underline underline-offset-2 hover:text-amber-200">{fuente}</a>
                    </td>
                    {['pais', 'industria'].map((a, i) => (
                      <td key={a} className={`py-2 text-right ${i ? '' : 'pr-3'} ${x[a] == null ? 'text-[12px] text-slate-400' : 'tabular whitespace-nowrap font-mono text-slate-100'}`}>
                        {x[a] == null ? t.metodos.noCubre : pct(x[a])}
                      </td>
                    ))}
                  </tr>
                )
              })}
            </Tabla>
          </div>
          <div id={ANCLAS.ganancia} className="mt-8 scroll-mt-48 xl:scroll-mt-32 xl:max-w-4xl">
            <Tabla titulo={t.ganancia.titulo} bajada={t.ganancia.bajada} columnas={t.ganancia.columnas} nota={t.ganancia.nota} testId={MARXIAN.account2023Profit}>
              {['ganancia', 'capital_fijo', 'capital_circulante', 'tasa_pct'].map((k) => {
                const x = data.ganancia_industria[k]
                const n = (y) => (k === 'tasa_pct' ? pct(y) : numero(y, idioma, 0))
                const [nombre, detalle] = t.ganancia.lista[k]
                return (
                  <tr key={k} className="border-b border-border/40 align-top">
                    <td className={`py-2 pr-3 ${k === 'tasa_pct' ? 'font-bold text-slate-100' : 'text-slate-200'}`}>
                      {nombre}<span className="block text-[12px] font-normal text-slate-400">{detalle}</span>
                    </td>
                    <td className={`${celda} ${k === 'tasa_pct' ? 'font-bold' : ''} text-slate-100`}>
                      {Array.isArray(x) ? rellenar(t.ramas.rango, { x: n(x[0]), y: n(x[1]) }) : n(x)}
                    </td>
                  </tr>
                )
              })}
            </Tabla>
            <p className="mt-2 text-[12px] text-slate-400">
              {t.ganancia.fuentes}{' '}
              {FUENTES_GANANCIA.map(([nombre, url], i) => (
                <span key={url}>{i > 0 && '; '}<a href={url} target="_blank" rel="noopener noreferrer"
                  className="text-amber-300 underline underline-offset-2 hover:text-amber-200">{nombre}</a></span>
              ))}.
            </p>
          </div>
          <p className="mt-5 max-w-4xl text-[12px] leading-relaxed text-slate-400">{t.nota}</p>
        </>
      )}
    </section>
  )
}
