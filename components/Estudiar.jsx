// «Podés estudiar», en Inicio: siete temas en tres niveles y un caso, cada uno con pregunta, qué mirar, cómo leerlo y un ejercicio.
// Usa <details>, como el recorrido: funciona sin JavaScript y el texto plegado llega en el HTML. Textos: lib/textos/estudiar.js.

import { ArrowUpRight } from 'lucide-react'
import PreguntarTutor from '@/components/PreguntarTutor'
import { ENLACE, Rico } from '@/components/Recorrido'
import { useDashboard } from '@/lib/dashboard-context'
import { ANCLAS } from '@/lib/anclas'
import DATOS from '@/lib/constants/estudiar.json'
import PLATAFORMAS from '@/lib/constants/plataformas.json'
import { INICIO } from '@/lib/constants/testIds'
import { numero, rellenar } from '@/lib/formato-numeros'
import { TEXTOS_ESTUDIAR } from '@/lib/textos/estudiar'
import { rutaVista } from '@/lib/vistas'

const FICHAS = 'https://github.com/1crisrock/Cantillon1/blob/main/docs/hito_a/decisiones/'
// Por tema: a qué sección de Cuentas marxistas lleva (o a qué ficha) y qué se propone leer, por idioma si cambia.
const TEMAS = {
  empezar: {
    reparto: { ancla: ANCLAS.reparto },
    ejercito: { ancla: ANCLAS.ejercito, lectura: { en: 'https://www.marxists.org/archive/marx/works/1867-c1/ch25.htm' } },
  },
  teoria: {
    ajustada: { ancla: ANCLAS.ajustada, lectura: `${FICHAS}D1a_reparto_ingreso_mixto.md` },
    criterios: { url: `${FICHAS}D2_trabajo_productivo.md`, lectura: `${FICHAS}ST_base_teorica_shaikh_tonak.md` },
    cvs: { ancla: ANCLAS.cvs, lectura: `${FICHAS}D5b_renglones_de_la_plusvalia.md`, experimental: true },
  },
  metodos: {
    metodos: { ancla: ANCLAS.metodos, lectura: `${FICHAS}MT_otros_metodos_2023.md`, experimental: true },
    ganancia: { ancla: ANCLAS.ganancia, lectura: `${FICHAS}TG_tasa_ganancia_industria_2023.md`, experimental: true },
  },
  caso: {
    plataformas: { url: PLATAFORMAS.pedidosya.fuente, lectura: PLATAFORMAS.rappi_colombia.fuente, filas: PLATAFORMAS.pedidosya.filas },
  },
}

const externo = { target: '_blank', rel: 'noopener noreferrer' }

// Datos publicados por una empresa, no por el INDEC: la fuente va siempre debajo.
function TablaEmpresa({ tabla, filas, idioma }) {
  return (
    <div className="rounded border border-slate-800 bg-[#0e131c] p-4">
      <table className="w-full text-left text-[15px]">
        <caption className="mb-2 text-left font-semibold text-slate-100">{tabla.titulo}</caption>
        <thead className="text-[14px] text-slate-400">
          <tr>
            <th scope="col" className="py-2 pr-4 font-normal">{tabla.columnas[0]}</th>
            <th scope="col" className="py-2 text-right font-normal">{tabla.columnas[1]}</th>
          </tr>
        </thead>
        <tbody>
          {filas.map((f) => (
            <tr key={f.id} className="border-t border-slate-800">
              <th scope="row" className="py-2 pr-4 font-normal text-slate-100">{tabla.filas[f.id]}<span className="block text-[13px] text-slate-400">{f.sociedad}</span></th>
              <td className="py-2 text-right tabular-nums text-slate-100">{numero(f.resultado, idioma, 2)}</td>
            </tr>
          ))}
        </tbody>
      </table>
      <p className="mt-3 text-[14px] text-slate-400">{tabla.nota}</p>
    </div>
  )
}

function Tema({ id, tema, destino, t, idioma, dato }) {
  const r = t.rotulos
  const lectura = destino.lectura?.[idioma] ?? (typeof destino.lectura === 'string' ? destino.lectura : null)
  return (
    <details name="estudiar" data-testid={`${INICIO.topic}-${id}`} className="group border-t border-slate-800">
      <summary className="flex cursor-pointer list-none items-center gap-4 py-4 hover:text-amber-200 [&::-webkit-details-marker]:hidden">
        <span className="flex-1">
          <span className="flex flex-wrap items-center gap-x-3 gap-y-1">
            <h4 className="text-[18px] font-semibold leading-snug">{tema.titulo}</h4>
            {destino.experimental && <span className="rounded-sm border border-orange-500/50 bg-orange-500/10 px-2 py-0.5 text-[12px] text-orange-300">{t.experimental}</span>}
          </span>
          <span className="mt-1 block text-[16px] leading-snug text-slate-300">{tema.pregunta}</span>
        </span>
        <span aria-hidden="true" className="text-[22px] text-slate-400 transition-transform group-open:rotate-45">+</span>
      </summary>
      <div className="max-w-[760px] space-y-5 pb-8 pt-1 text-[16px] text-slate-300">
        <p><Rico>{tema.descripcion}</Rico></p>
        {tema.tabla && <TablaEmpresa tabla={tema.tabla} filas={destino.filas} idioma={idioma} />}
        <div>
          <h5 className="font-semibold text-slate-100">{r.mirar}</h5>
          <p className="mt-1"><Rico>{dato(tema.mirar)}</Rico></p>
          <a href={destino.url ?? `${rutaVista('marxian', idioma)}#${destino.ancla}`} {...externo} data-testid={`${INICIO.topicLink}-${id}`}
            className="mt-3 inline-flex min-h-[44px] items-center gap-2 rounded border border-amber-700/70 px-4 text-[15px] font-medium text-amber-300 hover:bg-amber-500/10">
            {tema.enlace} <ArrowUpRight className="h-4 w-4 shrink-0" aria-hidden="true" />
          </a>
        </div>
        <div>
          <h5 className="font-semibold text-slate-100">{r.leer}</h5>
          <p className="mt-1"><Rico>{tema.leer}</Rico></p>
        </div>
        <div className="border-l-2 border-amber-500 pl-4">
          <h5 className="font-semibold text-amber-300">{r.proba}</h5>
          <p className="mt-1 text-slate-100">{dato(tema.ejercicio)}</p>
          <details className="mt-2">
            <summary className="cursor-pointer py-1 text-amber-400 hover:text-amber-200">{r.ver}</summary>
            <p className="mt-1">{dato(tema.respuesta)}</p>
          </details>
        </div>
        {tema.lectura && (
          <p className="text-[15px] text-slate-400">
            {r.lectura}: {tema.lectura[0]}{lectura ? <a href={lectura} {...externo} className={ENLACE}>{tema.lectura[1]}</a> : tema.lectura[1]}{tema.lectura[2]}
          </p>
        )}
        <PreguntarTutor pregunta={tema.tutor} />
      </div>
    </details>
  )
}

export default function Estudiar() {
  const { idioma } = useDashboard()
  const t = TEXTOS_ESTUDIAR[idioma]
  const n = (x) => numero(x, idioma, 1)
  const { reparto, ajustada } = DATOS
  const valores = {
    antes: n(reparto.antes[1]), despues: n(reparto.despues[1]),
    salarial: n(ajustada.salarial), ajustada: n(ajustada.ajustada), mixto: n(ajustada.mixto), puntos: ajustada.puntos,
    rappi: PLATAFORMAS.rappi_colombia.ganancia_cada_100,
  }
  return (
    <>
      <p className="mt-3 max-w-[660px] text-[17px] text-slate-300">{t.intro}</p>
      {Object.entries(TEMAS).map(([nivel, temas]) => (
        <div key={nivel} className="mt-9">
          <h3 className="mb-3 text-[17px] font-semibold text-amber-300">{t.niveles[nivel]}</h3>
          <div className="border-b border-slate-800">
            {Object.entries(temas).map(([id, destino]) => (
              <Tema key={id} id={id} tema={t.temas[id]} destino={destino} t={t} idioma={idioma} dato={(x) => rellenar(x, valores)} />
            ))}
          </div>
        </div>
      ))}
    </>
  )
}
