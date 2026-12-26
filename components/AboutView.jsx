'use client'

// About & Methodology (IMD-44). Plain text for readers outside the project: what is validated,
// what is experimental, why the Marxian categories show «not available», and where every number
// comes from. Draft to be reviewed by Pablo before the public release.

import { Fragment } from 'react'
import { ABOUT } from '@/lib/constants/testIds'
import { useDashboard } from '@/lib/dashboard-context'
import { SIGLA } from '@/lib/constants/marca'
import { TEXTOS_ABOUT } from '@/lib/textos/about'

const H2 = 'text-[11px] font-mono uppercase tracking-[0.25em] text-amber-400 mb-2'
const P = 'text-[12px] font-mono text-slate-300 leading-relaxed'

const VALIDACION = 'border-amber-500/40 text-amber-300 bg-amber-500/10'
const EXPERIMENTAL = 'border-violet-500/40 text-violet-300 bg-violet-500/10'
const PESTANAS = [['marxian', 'validacion'], ['backtest', 'validacion'], ['cantillon', 'experimental'], ['reproduction', 'experimental']]

export default function AboutView() {
  const { idioma, t: comun } = useDashboard()
  const t = TEXTOS_ABOUT[idioma]
  return (
    <div data-testid={ABOUT.page} className="container mx-auto px-4 py-6 max-w-5xl space-y-8">
      <header>
        <div className="text-[10px] font-mono tracking-[0.3em] uppercase text-amber-400/80 mb-1">{t.antetitulo}</div>
        <h1 className="text-2xl font-mono font-bold tracking-wider text-amber-300">{t.titulo}</h1>
        <p className={`${P} mt-3`}>
          <strong className="font-semibold text-slate-100">{SIGLA}, {comun.nombre}</strong>,{t.intro}
        </p>
      </header>

      <section>
        <h2 className={H2}>{t.pestanas}</h2>
        <table data-testid={ABOUT.statusTable} className="w-full border-collapse font-mono text-[11px]">
          <thead>
            <tr className="text-left text-muted-foreground uppercase tracking-wider">
              {t.columnas.map((c) => <th key={c} className="py-1.5 pr-3 border-b border-border/60 font-normal">{c}</th>)}
            </tr>
          </thead>
          <tbody>
            {PESTANAS.map(([id, estado]) => (
              <tr key={id} className="align-top">
                <td className="py-2 pr-3 text-slate-200">{comun.vistas[id]}</td>
                <td className="py-2 pr-3">
                  <span className={`inline-block px-1.5 py-0.5 rounded-sm border text-[9px] uppercase tracking-wider ${estado === 'validacion' ? VALIDACION : EXPERIMENTAL}`}>{t.estados[estado]}</span>
                </td>
                <td className="py-2 text-slate-400 leading-relaxed">{t.filas[id]}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>

      <section>
        <h2 className={H2}>{t.porQue}</h2>
        <div className={`${P} space-y-2`}>
          {t.porQueParrafos.map((x) => <p key={x}>{x}</p>)}
        </div>
      </section>

      <section>
        <h2 className={H2}>{t.leer}</h2>
        <ul className={`${P} list-disc pl-5 space-y-1`}>
          {t.leerLista.map((x) => <li key={x}>{x}</li>)}
        </ul>
      </section>

      <section>
        <h2 className={H2}>{t.siglas}</h2>
        <dl className={`${P} grid gap-x-4 gap-y-1.5 sm:grid-cols-[90px_1fr]`}>
          {t.siglasLista.map(([sigla, texto]) => (
            <Fragment key={sigla}><dt className="text-slate-100">{sigla}</dt><dd>{texto}</dd></Fragment>
          ))}
        </dl>
      </section>

      <section data-testid={ABOUT.sources}>
        <h2 className={H2}>{t.fuentes}</h2>
        <p className={`${P} mb-3`}>
          {t.fuentesTexto.replace('{cantillon}', comun.vistas.cantillon)}
        </p>
        <table className="w-full border-collapse font-mono text-[11px]">
          <tbody>
            {t.fuentesLista.map(([name, where, use]) => (
              <tr key={name} className="align-top border-b border-border/40">
                <td className="py-1.5 pr-3 text-slate-200">{name}</td>
                <td className="py-1.5 pr-3 text-slate-500 whitespace-nowrap">{where}</td>
                <td className="py-1.5 text-slate-400">{use}</td>
              </tr>
            ))}
          </tbody>
        </table>
        <p className="mt-3 text-[10px] font-mono text-slate-500 leading-relaxed">
          {t.atribucion}
        </p>
      </section>

      <section data-testid={ABOUT.privacy}>
        <h2 className={H2}>{t.privacidad}</h2>
        <div className={`${P} space-y-2`}>
          {t.privacidadParrafos.map((x) => <p key={x}>{x}</p>)}
        </div>
      </section>

      <section data-testid={ABOUT.disclaimer} className="rounded-sm border border-border/60 bg-black/20 px-4 py-3">
        <h2 className={H2}>{t.aviso}</h2>
        <p className={P}>
          {t.avisoTexto}
        </p>
      </section>
    </div>
  )
}
