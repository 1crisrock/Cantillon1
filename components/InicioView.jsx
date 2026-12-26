'use client'

// Pantalla de inicio. Textos en lib/textos/inicio.js. Los porcentajes salen de lib/constants/inicio.json y un test los compara con el
// motor. No usa datos en vivo: llega completa desde el servidor.

import Recorrido from '@/components/Recorrido'
import VistaLink from '@/components/VistaLink'
import { INICIO } from '@/lib/constants/testIds'
import DATOS from '@/lib/constants/inicio.json'
import { useDashboard } from '@/lib/dashboard-context'
import { TEXTOS_INICIO } from '@/lib/textos/inicio'
import { IDIOMAS, rutaVista } from '@/lib/vistas'

const FICHAS = 'https://github.com/1crisrock/Cantillon1/tree/main/docs/hito_a/decisiones'
const COLORES = { asalariados: '#ffb020', ingreso_mixto: '#8f671c', excedente_bruto: '#2a86ae' }
const ENLACE = 'text-amber-400 underline underline-offset-4 hover:text-amber-200'
const TITULO = 'text-[28px] sm:text-[30px] leading-tight tracking-tight font-bold'

export default function InicioView() {
  const { idioma, t: comun } = useDashboard()
  const t = TEXTOS_INICIO[idioma]
  const c = t.comparacion
  const enEspanol = idioma === IDIOMAS[0]
  const pct = (n) => (enEspanol ? `${Math.abs(n).toFixed(1).replace('.', ',')} %` : `${Math.abs(n).toFixed(1)}%`)
  const partes = Object.keys(COLORES).map((k) => ({ valor: DATOS[k], nombre: c.partes[k], color: COLORES[k] }))
  return (
    <main data-testid={INICIO.page} className="mx-auto max-w-[1168px] px-6 pb-20 leading-relaxed text-slate-100">
      <section className="pb-14 pt-14 sm:pt-[72px]">
        <p className="mb-4 text-[17px] font-medium text-amber-300">{comun.nombre}</p>
        <h1 className="max-w-[860px] text-balance text-[clamp(34px,5vw,56px)] font-bold leading-[1.08] tracking-tight">
          {t.titulo}
        </h1>
        <p className="mt-6 max-w-[660px] text-[19px] text-slate-300">
          {t.bajada}
        </p>
        <p className="mt-3 max-w-[660px] text-[15px] text-slate-400">{comun.independencia}</p>
        <div className="mt-8 flex flex-wrap gap-3">
          {enEspanol && (
            <a data-testid={INICIO.startLink} href="#recorrido"
              className="inline-flex min-h-[48px] items-center rounded bg-amber-400 px-6 text-[16px] font-semibold text-[#120d02] hover:bg-amber-300">
              {t.empezar}
            </a>
          )}
          <VistaLink vista="marxian" data-testid={INICIO.accountsLink}
            className="inline-flex min-h-[48px] items-center rounded border border-amber-700/70 px-6 text-[16px] font-medium text-amber-300 hover:bg-amber-500/10">
            {t.irCuentas}
          </VistaLink>
        </div>
      </section>

      <section aria-labelledby="inicio-cuentas" className="rounded-md border border-slate-800 bg-[#0e131c] p-5 sm:p-8">
        <h2 id="inicio-cuentas" className="text-[24px] font-semibold leading-snug">{c.titulo}</h2>
        <p className="mt-1 text-[15px] text-slate-400">{c.cuando}</p>

        <h3 className="mb-2.5 mt-7 text-[16px] font-semibold">{c.publicado}</h3>
        <div role="img" aria-label={partes.map((p) => `${p.nombre}: ${pct(p.valor)}`).join('; ')} className="flex h-14 gap-[3px]">
          {partes.map((p) => <div key={p.nombre} style={{ flex: `${p.valor} 1 0`, background: p.color }} />)}
        </div>
        <dl data-testid={INICIO.shares} className="mt-4 grid grid-cols-[repeat(auto-fit,minmax(200px,1fr))] gap-x-5 gap-y-3.5">
          {partes.map((p) => (
            <div key={p.nombre} className="relative flex flex-col-reverse justify-end pl-6">
              <dt className="text-[15px] text-slate-300">{p.nombre}</dt>
              <dd className="text-[24px] font-bold leading-tight">
                <span aria-hidden="true" className="absolute left-0 top-2 h-3.5 w-3.5 rounded-sm" style={{ background: p.color }} />
                {pct(p.valor)}
              </dd>
            </div>
          ))}
        </dl>
        <p className="mt-4 text-[14px] text-slate-400">
          {c.resto.replace('{x}', pct(DATOS.otros_impuestos_netos))}
        </p>

        <h3 className="mb-2.5 mt-8 text-[16px] font-semibold">{c.teoria}</h3>
        <div className="grid grid-cols-[repeat(auto-fit,minmax(240px,1fr))] gap-3">
          {c.categorias.map(([nombre, texto]) => (
            <div key={nombre} className="rounded border border-dashed border-slate-500 p-4">
              <h4 className="text-[17px] font-semibold">{nombre}</h4>
              <p className="mt-1.5 text-[15px] text-slate-300">{texto}</p>
            </div>
          ))}
        </div>
        <p className="mt-5 max-w-[760px] text-[16px] text-slate-200">
          {c.aviso[0]}<a href={FICHAS} target="_blank" rel="noopener noreferrer" className={ENLACE}>{c.aviso[1]}</a>{c.aviso[2]}
        </p>
      </section>

      <section id="recorrido" aria-labelledby="inicio-recorrido" className="scroll-mt-16 pt-[72px]">
        <h2 id="inicio-recorrido" className={TITULO}>{t.recorrido.titulo}</h2>
        {enEspanol ? <Recorrido /> : (
          <div className="mt-3 max-w-[660px] space-y-4 text-[17px] text-slate-300">
            <p>{t.recorrido.soloEspanol}</p>
            <a href={`${rutaVista('inicio', 'es')}#recorrido`} hrefLang="es" className={ENLACE}>{t.recorrido.abrir}</a>
          </div>
        )}
      </section>

      <section aria-labelledby="inicio-alcance" className="pt-[72px]">
        <h2 id="inicio-alcance" className={TITULO}>{t.alcance.titulo}</h2>
        <div className="mt-6 grid gap-x-12 gap-y-8 sm:grid-cols-2">
          <div>
            <h3 className="text-[18px] font-semibold text-amber-300">{t.alcance.si}</h3>
            <ul className="mt-3 list-disc space-y-2 pl-5 text-[16px] text-slate-200">
              {t.alcance.siLista.map((x) => <li key={x}>{x}</li>)}
            </ul>
          </div>
          <div>
            <h3 className="text-[18px] font-semibold text-slate-300">{t.alcance.no}</h3>
            <ul className="mt-3 list-disc space-y-2 pl-5 text-[16px] text-slate-200">
              {t.alcance.noLista.map((x) => <li key={x}>{x}</li>)}
            </ul>
          </div>
        </div>
      </section>

      <section aria-labelledby="inicio-experimental" className="mt-16 rounded-md border border-violet-900 bg-[#15121f] p-6 sm:px-7">
        <h2 id="inicio-experimental" className="text-[19px] font-semibold text-violet-200">{t.experimental.titulo}</h2>
        <p className="mt-2 max-w-[780px] text-[16px] text-slate-300">
          {t.experimental.texto.replace('{a}', comun.vistas.cantillon).replace('{b}', comun.vistas.reproduction)}
        </p>
      </section>

      <footer className="mt-16 border-t border-slate-800 pt-6 text-[14px] text-slate-400">
        {t.pie}
      </footer>
    </main>
  )
}
