// Recorrido por etapas de Inicio: una pregunta, un dato o ejemplo, una explicación corta y un ejercicio.
// Usa <details>: funciona sin JavaScript y el texto plegado llega igual en el HTML. Una sola etapa abierta por vez.
// Los datos salen de lib/constants/inicio.json (un test los compara con el motor); los ejemplos inventados lo dicen.

import PreguntarTutor from '@/components/PreguntarTutor'
import VistaLink from '@/components/VistaLink'
import { useDashboard } from '@/lib/dashboard-context'
import { INICIO } from '@/lib/constants/testIds'
import DATOS from '@/lib/constants/inicio.json'

const n = (x) => Math.abs(x).toFixed(1).replace('.', ',')
const ENLACE = 'text-amber-400 underline underline-offset-4 hover:text-amber-200'
const LECTURA_SPG = 'https://www.marxists.org/espanol/m-e/1860s/65-salar.htm'
const FICHA_ST = 'https://github.com/1crisrock/Cantillon1/blob/main/docs/hito_a/decisiones/ST_base_teorica_shaikh_tonak.md'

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

const ETAPAS = [
  {
    pregunta: '¿Cómo se reparte lo que se produce?',
    rotulo: 'El dato · INDEC, primer trimestre de 2024',
    muestra: (
      <p>
        De cada 100 pesos de valor agregado, <strong>{n(DATOS.asalariados)}</strong> fueron para los asalariados,{' '}
        <strong>{n(DATOS.ingreso_mixto)}</strong> para el ingreso mixto y <strong>{n(DATOS.excedente_bruto)}</strong> para el
        excedente. Los otros impuestos, netos de subsidios, restaron {n(DATOS.otros_impuestos_netos)}. Es el gráfico de arriba.
      </p>
    ),
    explicacion: (
      <>
        <p>
          El <strong>valor agregado</strong> es lo que vale la producción menos los insumos que se usaron para hacerla. Con esa
          suma se pagan los salarios y las contribuciones. El <strong>ingreso mixto</strong> es sobre todo de cuentapropistas:
          junta lo que ganan por trabajar y lo que ganan por ser dueños.
        </p>
        <p>Lo que queda es el <strong>excedente</strong>. Se llama «bruto» porque todavía no se descontó el desgaste de las máquinas.</p>
      </>
    ),
    ejercicio: 'Imaginá que los salarios suben 10 % en pesos y el valor agregado sube 20 %. ¿La parte de los asalariados sube o baja?',
    respuesta: 'Baja. Cobran más pesos, pero reciben una porción más chica del total. Por eso acá miramos porcentajes y no montos.',
    lectura: 'Para esta etapa no hace falta leer nada.',
    tutor: '¿Qué es el valor agregado? Explicámelo con un ejemplo simple.',
  },
  {
    pregunta: '¿De dónde sale la ganancia?',
    rotulo: 'El ejemplo · números inventados',
    muestra: (
      <>
        <p>Una persona trabaja 8 horas. En las primeras 5 produce un valor igual a su salario. Las otras 3 también produce, pero nadie se las paga.</p>
        <Barra etiqueta="Jornada de 8 horas: 5 pagas y 3 no pagas" partes={[
          ['5 horas pagas', 5, 'bg-[#ffb020] text-[#120d02]'], ['3 no pagas', 3, 'bg-[#2a86ae] text-white']]} />
      </>
    ),
    explicacion: (
      <>
        <p>
          Para Marx, la ganancia sale de ese trabajo no pagado. A la parte que repone el salario la llama{' '}
          <strong>capital variable</strong> y se escribe <strong>v</strong>: acá, 5 horas. A la parte no pagada la llama{' '}
          <strong>plusvalía</strong> y se escribe <strong>s</strong>: acá, 3 horas.
        </p>
        <p>Si dividís s por v tenés la <strong>tasa de plusvalía</strong>: 3 / 5, o sea 60 %. Dice cuánto trabajo no pago hay por cada hora paga.</p>
      </>
    ),
    ejercicio: 'La jornada pasa a 9 horas y el salario no cambia. ¿Cuánto da ahora la tasa de plusvalía?',
    respuesta: 'Las horas pagas siguen siendo 5 y las no pagas pasan a 4. La tasa es 4 / 5, o sea 80 %.',
    lectura: <>Si querés leer: Marx, <a href={LECTURA_SPG} target="_blank" rel="noopener noreferrer" className={ENLACE}><em>Salario, precio y ganancia</em></a>, capítulos VI a VIII. Es corto y nació como una exposición para trabajadores.</>,
    tutor: 'Explicame la diferencia entre trabajo pago y trabajo no pago con un ejemplo inventado.',
  },
  {
    pregunta: '¿El excedente del INDEC es la plusvalía?',
    rotulo: 'La comparación',
    muestra: (
      <p>
        El INDEC publica un excedente del <strong>{n(DATOS.excedente_bruto)} %</strong> del valor agregado. Parece la plusvalía de
        la etapa 2, pero no lo es.
      </p>
    ),
    explicacion: (
      <>
        <p>Miden cosas distintas, por tres motivos:</p>
        <ul className="list-disc space-y-1.5 pl-5">
          <li><strong>Le sobra algo:</strong> incluye el desgaste de las máquinas, que no es valor nuevo.</li>
          <li><strong>Le faltan impuestos:</strong> el IVA, por ejemplo, queda afuera. En el criterio de este proyecto, sale de la plusvalía.</li>
          <li><strong>Le faltan salarios:</strong> los del comercio, por ejemplo. Para Shaikh y Tonak, la base teórica que usamos, se pagan con plusvalía producida en otro lado.</li>
        </ul>
        <p>Por eso la app dice «no disponible»: falta decidir y calcular cada ajuste.</p>
      </>
    ),
    ejercicio: `Alguien divide ${n(DATOS.excedente_bruto)} por ${n(DATOS.asalariados)} y dice que esa es la tasa de plusvalía de la Argentina. ¿Qué le contestás?`,
    respuesta: 'Que dividió el excedente bruto por todas las remuneraciones. Ni uno es la plusvalía ni las otras son el capital variable. Sirve para comparar el reparto del ingreso, no para medir la explotación.',
    lectura: <>Si querés ver el criterio del proyecto: <a href={FICHA_ST} target="_blank" rel="noopener noreferrer" className={ENLACE}>ficha sobre Shaikh y Tonak</a>.</>,
    tutor: '¿Por qué el excedente que publica el INDEC no es la plusvalía?',
  },
]
const PROXIMAS = ['¿Quién produce valor?', '¿Para qué sirve el desempleo?', '¿Qué pasa con la tasa de ganancia?']

function Etapa({ numero, etapa, abierta }) {
  return (
    <details name="recorrido" open={abierta} data-testid={`${INICIO.stage}-${numero}`} className="group border-t border-slate-800">
      <summary className="flex cursor-pointer list-none items-center gap-4 py-5 [&::-webkit-details-marker]:hidden hover:text-amber-200">
        <span className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full border border-amber-600/70 text-[16px] font-bold text-amber-300 group-open:bg-amber-400 group-open:text-[#120d02]">{numero}</span>
        <h3 className="flex-1 text-[19px] font-semibold leading-snug sm:text-[21px]">{etapa.pregunta}</h3>
        <span aria-hidden="true" className="text-[22px] text-slate-400 transition-transform group-open:rotate-45">+</span>
      </summary>
      <div className="max-w-[760px] space-y-5 pb-9 text-[16px] text-slate-300 sm:pl-[52px]">
        <div className="space-y-3 rounded border border-slate-800 bg-[#0e131c] p-5 text-[17px] text-slate-100">
          <p className="text-[14px] text-slate-400">{etapa.rotulo}</p>
          {etapa.muestra}
        </div>
        <div className="space-y-3">{etapa.explicacion}</div>
        <div className="border-l-2 border-amber-500 pl-4">
          <h4 className="font-semibold text-amber-300">Probá vos</h4>
          <p className="mt-1 text-slate-100">{etapa.ejercicio}</p>
          <details className="mt-2">
            <summary className="cursor-pointer py-1 text-amber-400 hover:text-amber-200">Ver la respuesta</summary>
            <p className="mt-1">{etapa.respuesta}</p>
          </details>
        </div>
        <p className="text-[15px] text-slate-400">{etapa.lectura}</p>
        <PreguntarTutor pregunta={etapa.tutor} />
      </div>
    </details>
  )
}

export default function Recorrido() {
  const { t } = useDashboard()
  return (
    <>
      <p className="mt-3 max-w-[660px] text-[17px] text-slate-300">
        Tres etapas cortas. Cada una tiene una pregunta, un dato o un ejemplo y un ejercicio. No hace falta saber economía ni hacerlas todas juntas.
      </p>
      <div className="mt-7 border-b border-slate-800">
        {ETAPAS.map((e, i) => <Etapa key={e.pregunta} numero={i + 1} etapa={e} abierta={i === 0} />)}
      </div>
      <div className="mt-8 max-w-[760px] space-y-3 text-[16px] text-slate-300">
        <p className="text-slate-100">Con estas tres etapas ya podés leer un dato del INDEC con criterio.</p>
        <p>
          Para seguir, mirá cómo cambió el reparto en{' '}
          <VistaLink vista="marxian" data-testid={INICIO.tourAccountsLink} className={ENLACE}>{t.vistas.marxian}</VistaLink>, cómo se controla un trimestre en{' '}
          <VistaLink vista="backtest" data-testid={INICIO.tourBacktestLink} className={ENLACE}>{t.vistas.backtest}</VistaLink> y de dónde sale cada dato en{' '}
          <VistaLink vista="about" data-testid={INICIO.aboutLink} className={ENLACE}>{t.vistas.about}</VistaLink>.
        </p>
        <p className="text-slate-400">En preparación: {PROXIMAS.join(' ')}</p>
      </div>
    </>
  )
}
