// Recorrido por etapas de Inicio: una pregunta, un dato o ejemplo, una explicación corta y un ejercicio.
// Usa <details>: funciona sin JavaScript y el texto plegado llega igual en el HTML. Una sola etapa abierta por vez.
// Textos en lib/textos/recorrido.js; los datos, en lib/constants/inicio.json (un test los compara con el motor).

import PreguntarTutor from '@/components/PreguntarTutor'
import VistaLink from '@/components/VistaLink'
import { useDashboard } from '@/lib/dashboard-context'
import { tramos } from '@/lib/chat/formato'
import { INICIO } from '@/lib/constants/testIds'
import DATOS from '@/lib/constants/inicio.json'
import { numero, rellenar } from '@/lib/formato-numeros'
import { TEXTOS_RECORRIDO } from '@/lib/textos/recorrido'

export const ENLACE = 'text-amber-400 underline underline-offset-4 hover:text-amber-200'

function Barra({ partes, etiqueta }) {
  return (
    <div role="img" aria-label={etiqueta} className="flex h-12 gap-[3px] text-[14px] font-semibold">
      {partes.map(([texto, peso, clase]) => (
        <div key={texto} style={{ flex: `${peso} 1 0` }} className={`flex min-w-0 items-center overflow-hidden px-3 ${clase}`}>
          <span className="truncate">{texto}</span>
        </div>
      ))}
    </div>
  )
}

// **negrita** en los textos; el mismo separador que usa el tutor.
export function Rico({ children }) {
  return tramos(children).map((x, i) => (x.estilo === 'negrita' ? <strong key={i} className="text-slate-50">{x.texto}</strong> : x.texto))
}

function Lectura({ partes: [antes, titulo, despues, url] }) {
  return <>{antes}{url && <a href={url} target="_blank" rel="noopener noreferrer" className={ENLACE}>{titulo}</a>}{despues}</>
}

function Etapa({ orden, etapa, abierta, t, dato }) {
  return (
    <details name="recorrido" open={abierta} data-testid={`${INICIO.stage}-${orden}`} className="group border-t border-slate-800">
      <summary className="flex cursor-pointer list-none items-center gap-4 py-5 [&::-webkit-details-marker]:hidden hover:text-amber-200">
        <span className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full border border-amber-600/70 text-[16px] font-bold text-amber-300 group-open:bg-amber-400 group-open:text-[#120d02]">{orden}</span>
        <h3 className="flex-1 text-[19px] font-semibold leading-snug sm:text-[21px]">{etapa.pregunta}</h3>
        <span aria-hidden="true" className="text-[22px] text-slate-400 transition-transform group-open:rotate-45">+</span>
      </summary>
      <div className="max-w-[760px] space-y-5 pb-9 text-[16px] text-slate-300 sm:pl-[52px]">
        <div className="space-y-3 rounded border border-slate-800 bg-[#0e131c] p-5 text-[17px] text-slate-100">
          <p className="text-[14px] text-slate-400">{etapa.rotulo}</p>
          <p><Rico>{dato(etapa.muestra)}</Rico></p>
          {etapa.barra && (
            <Barra etiqueta={etapa.barra.etiqueta} partes={[
              [etapa.barra.pagas, 5, 'bg-[#ffb020] text-[#120d02]'], [etapa.barra.noPagas, 3, 'bg-[#2a86ae] text-white']]} />
          )}
        </div>
        <div className="space-y-3">
          {etapa.explicacion.map((x) => <p key={x}><Rico>{x}</Rico></p>)}
          {etapa.motivos && <ul className="list-disc space-y-1.5 pl-5">{etapa.motivos.map((x) => <li key={x}><Rico>{x}</Rico></li>)}</ul>}
          {etapa.cierre && <p>{etapa.cierre}</p>}
        </div>
        <div className="border-l-2 border-amber-500 pl-4">
          <h4 className="font-semibold text-amber-300">{t.proba}</h4>
          <p className="mt-1 text-slate-100">{dato(etapa.ejercicio)}</p>
          <details className="mt-2">
            <summary className="cursor-pointer py-1 text-amber-400 hover:text-amber-200">{t.ver}</summary>
            <p className="mt-1">{etapa.respuesta}</p>
          </details>
        </div>
        <p className="text-[15px] text-slate-400"><Lectura partes={etapa.lectura} /></p>
        <PreguntarTutor pregunta={etapa.tutor} />
      </div>
    </details>
  )
}

export default function Recorrido() {
  const { idioma, t: comun } = useDashboard()
  const t = TEXTOS_RECORRIDO[idioma]
  const n = (x) => numero(Math.abs(x), idioma, 1)
  const valores = {
    asalariados: n(DATOS.asalariados), mixto: n(DATOS.ingreso_mixto), excedente: n(DATOS.excedente_bruto), otros: n(DATOS.otros_impuestos_netos),
  }
  const enlaces = [['marxian', INICIO.tourAccountsLink], ['backtest', INICIO.tourBacktestLink], ['about', INICIO.aboutLink]]
  return (
    <>
      <p className="mt-3 max-w-[660px] text-[17px] text-slate-300">{t.intro}</p>
      <div className="mt-7 border-b border-slate-800">
        {t.etapas.map((e, i) => <Etapa key={e.pregunta} orden={i + 1} etapa={e} abierta={i === 0} t={t} dato={(x) => rellenar(x, valores)} />)}
      </div>
      <div className="mt-8 max-w-[760px] space-y-3 text-[16px] text-slate-300">
        <p className="text-slate-100">{t.final}</p>
        <p>
          {enlaces.map(([vista, testId], i) => (
            <span key={vista}>{t.seguir[i]}<VistaLink vista={vista} data-testid={testId} className={ENLACE}>{comun.vistas[vista]}</VistaLink></span>
          ))}{t.seguir[3]}
        </p>
        <p>{t.temas[0]}<a href="#estudiar" className={ENLACE}>{t.temas[1]}</a>{t.temas[2]}</p>
        <p className="text-slate-400">{t.preparacion}</p>
      </div>
    </>
  )
}
