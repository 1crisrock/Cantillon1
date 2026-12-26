// Pantalla de inicio, en español. Los porcentajes salen de lib/constants/inicio.json y un test los compara con el
// motor. No usa hooks ni datos en vivo: se arma completa en el servidor.

import VistaLink from '@/components/VistaLink'
import { INICIO } from '@/lib/constants/testIds'
import DATOS from '@/lib/constants/inicio.json'
import { INDEPENDENCIA, NOMBRE } from '@/lib/constants/marca'

const FICHAS = 'https://github.com/1crisrock/Cantillon1/tree/main/docs/hito_a/decisiones'
const pct = (n) => `${Math.abs(n).toFixed(1).replace('.', ',')} %`

const PARTES = [
  { valor: DATOS.asalariados, nombre: 'Asalariados', color: '#ffb020' },
  { valor: DATOS.ingreso_mixto, nombre: 'Ingreso mixto, sobre todo de cuentapropistas', color: '#8f671c' },
  { valor: DATOS.excedente_bruto, nombre: 'Excedente bruto', color: '#2a86ae' },
]
const CATEGORIAS = [
  ['Capital constante, c', 'Insumos y desgaste de las máquinas. Los insumos quedan fuera del valor agregado; el desgaste está dentro del excedente bruto.'],
  ['Capital variable, v', 'Salarios del trabajo productivo. No son todos los salarios.'],
  ['Plusvalía, s', 'Trabajo no pagado. No es lo mismo que el excedente que publica el INDEC.'],
]
const ENLACE = 'text-amber-400 underline underline-offset-4 hover:text-amber-200'
const TITULO = 'text-[28px] sm:text-[30px] leading-tight tracking-tight font-bold'

function Paso({ titulo, children }) {
  return (
    <li className="flex flex-wrap gap-x-8 gap-y-2 border-t border-slate-800 py-6 last:border-b">
      <h3 className="flex-[1_1_260px] text-[19px] font-semibold">{titulo}</h3>
      <div className="flex-[2_1_300px] space-y-2.5 text-[16px] text-slate-300 lg:flex-[2_1_460px]">{children}</div>
    </li>
  )
}

export default function InicioView() {
  return (
    <main data-testid={INICIO.page} lang="es-AR" className="mx-auto max-w-[1168px] px-6 pb-20 leading-relaxed text-slate-100">
      <section className="pb-14 pt-14 sm:pt-[72px]">
        <p className="mb-4 text-[17px] font-medium text-amber-300">{NOMBRE}</p>
        <h1 className="max-w-[860px] text-balance text-[clamp(34px,5vw,56px)] font-bold leading-[1.08] tracking-tight">
          Estudiar marxismo cuantitativo con datos de la Argentina
        </h1>
        <p className="mt-6 max-w-[660px] text-[19px] text-slate-300">
          El INDEC publica salarios, excedente y valor agregado. La teoría pregunta por el capital constante, el capital
          variable y la plusvalía. Esta app sirve para aprender qué separa una cosa de la otra.
        </p>
        <p className="mt-3 max-w-[660px] text-[15px] text-slate-400">{INDEPENDENCIA}</p>
        <div className="mt-8 flex flex-wrap gap-3">
          <a data-testid={INICIO.startLink} href="#recorrido"
            className="inline-flex min-h-[48px] items-center rounded bg-amber-400 px-6 text-[16px] font-semibold text-[#120d02] hover:bg-amber-300">
            Empezar el recorrido
          </a>
          <VistaLink vista="marxian" data-testid={INICIO.accountsLink}
            className="inline-flex min-h-[48px] items-center rounded border border-amber-700/70 px-6 text-[16px] font-medium text-amber-300 hover:bg-amber-500/10">
            Ir a las cuentas
          </VistaLink>
        </div>
      </section>

      <section aria-labelledby="inicio-cuentas" className="rounded-md border border-slate-800 bg-[#0e131c] p-5 sm:p-8">
        <h2 id="inicio-cuentas" className="text-[24px] font-semibold leading-snug">El mismo trimestre, visto de dos maneras</h2>
        <p className="mt-1 text-[15px] text-slate-400">Argentina, primer trimestre de 2024</p>

        <h3 className="mb-2.5 mt-7 text-[16px] font-semibold">Lo que publica el INDEC: cómo se reparte el valor agregado</h3>
        <div role="img" aria-label={PARTES.map((p) => `${p.nombre}: ${pct(p.valor)}`).join('; ')} className="flex h-14 gap-[3px]">
          {PARTES.map((p) => <div key={p.nombre} style={{ flex: `${p.valor} 1 0`, background: p.color }} />)}
        </div>
        <dl data-testid={INICIO.shares} className="mt-4 grid grid-cols-[repeat(auto-fit,minmax(200px,1fr))] gap-x-5 gap-y-3.5">
          {PARTES.map((p) => (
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
          Los otros impuestos a la producción, netos de subsidios, restan {pct(DATOS.otros_impuestos_netos)}. Fuente: INDEC,
          cuenta de generación del ingreso.
        </p>

        <h3 className="mb-2.5 mt-8 text-[16px] font-semibold">Lo que pregunta la teoría: todavía no disponible</h3>
        <div className="grid grid-cols-[repeat(auto-fit,minmax(240px,1fr))] gap-3">
          {CATEGORIAS.map(([nombre, texto]) => (
            <div key={nombre} className="rounded border border-dashed border-slate-500 p-4">
              <h4 className="text-[17px] font-semibold">{nombre}</h4>
              <p className="mt-1.5 text-[15px] text-slate-300">{texto}</p>
            </div>
          ))}
        </div>
        <p className="mt-5 max-w-[760px] text-[16px] text-slate-200">
          Los porcentajes de arriba no se pueden leer como v y s. Pasar de una fila a la otra exige decisiones teóricas,
          que se <a href={FICHAS} target="_blank" rel="noopener noreferrer" className={ENLACE}>documentan una por una</a> antes de calcular.
        </p>
      </section>

      <section id="recorrido" aria-labelledby="inicio-recorrido" className="scroll-mt-16 pt-[72px]">
        <h2 id="inicio-recorrido" className={TITULO}>Un recorrido para empezar</h2>
        <ol className="mt-7">
          <Paso titulo="1. Leé primero">
            <p>La app acompaña a los textos, no los reemplaza. Tres puntos de partida:</p>
            <ul className="list-disc space-y-1.5 pl-5">
              <li>Marx, <em>El capital</em>, tomo I: plusvalía y ejército industrial de reserva.</li>
              <li>Marx, <em>El capital</em>, tomo III, sección tercera: la tasa de ganancia.</li>
              <li>Shaikh y Tonak, <em lang="en">Measuring the Wealth of Nations</em> (1994): la base teórica de este proyecto.</li>
            </ul>
          </Paso>
          <Paso titulo="2. Mirá las cuentas">
            <p>¿Qué parte del valor agregado va a los asalariados? ¿Cómo cambió desde 2016? ¿Cuánta gente forma el ejército de reserva?</p>
            <p><VistaLink vista="marxian" data-testid={INICIO.tourAccountsLink} className={ENLACE}>Abrir Marxian Accounts</VistaLink></p>
          </Paso>
          <Paso titulo="3. Preguntate qué falta">
            <p>Cada indicador «no disponible» dice qué necesita. Entender por qué falta ya es estudiar el método.</p>
          </Paso>
          <Paso titulo="4. Contrastá">
            <p>
              Backtesting revisa un trimestre contra sus controles y About detalla cada fuente. El tutor, en prueba con el
              equipo, responde dudas y muestra qué consultó.
            </p>
            <p className="flex flex-wrap gap-x-6 gap-y-2">
              <VistaLink vista="backtest" data-testid={INICIO.tourBacktestLink} className={ENLACE}>Abrir Backtesting</VistaLink>
              <VistaLink vista="about" data-testid={INICIO.aboutLink} className={ENLACE}>Abrir About</VistaLink>
            </p>
          </Paso>
        </ol>
      </section>

      <section aria-labelledby="inicio-alcance" className="pt-[72px]">
        <h2 id="inicio-alcance" className={TITULO}>Hasta dónde llega hoy</h2>
        <div className="mt-6 grid gap-x-12 gap-y-8 sm:grid-cols-2">
          <div>
            <h3 className="text-[18px] font-semibold text-amber-300">Podés estudiar</h3>
            <ul className="mt-3 list-disc space-y-2 pl-5 text-[16px] text-slate-200">
              <li>El reparto del ingreso por trimestre, desde 2016.</li>
              <li>Desempleo, informalidad y ejército de reserva, desde 2024.</li>
              <li>Los criterios que propone la teoría para pasar de un dato a una categoría.</li>
            </ul>
          </div>
          <div>
            <h3 className="text-[18px] font-semibold text-slate-300">Todavía no</h3>
            <ul className="mt-3 list-disc space-y-2 pl-5 text-[16px] text-slate-200">
              <li>La tasa de plusvalía y la tasa de ganancia de la Argentina.</li>
              <li>Resultados por industria o por empresa.</li>
              <li>Comparaciones con otros países.</li>
            </ul>
          </div>
        </div>
      </section>

      <section aria-labelledby="inicio-experimental" className="mt-16 rounded-md border border-violet-900 bg-[#15121f] p-6 sm:px-7">
        <h2 id="inicio-experimental" className="text-[19px] font-semibold text-violet-200">Pestañas experimentales</h2>
        <p className="mt-2 max-w-[780px] text-[16px] text-slate-300">
          Cantillon &amp; Fiscal y Fiscal Redistribution son exploratorias. La primera mezcla series observadas con otras
          modeladas; la segunda reagrupa flujos fiscales, que no son categorías de valor. No las uses para citar resultados.
        </p>
      </section>

      <footer className="mt-16 border-t border-slate-800 pt-6 text-[14px] text-slate-400">
        Investigación con datos públicos del INDEC. No es estadística oficial ni asesoramiento. Los cálculos y los errores son
        de este proyecto.
      </footer>
    </main>
  )
}
