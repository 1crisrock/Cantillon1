'use client'

// About & Methodology (IMD-44). Plain text for readers outside the project: what is validated,
// what is experimental, why the Marxian categories show «not available», and where every number
// comes from. Draft to be reviewed by Pablo before the public release.

import { ABOUT } from '@/lib/constants/testIds'
import { NOMBRE, SIGLA } from '@/lib/constants/marca'

const H2 = 'text-[11px] font-mono uppercase tracking-[0.25em] text-amber-400 mb-2'
const P = 'text-[12px] font-mono text-slate-300 leading-relaxed'

const STATUS = [
  {
    tab: 'Marxian Accounts',
    status: 'Conventional account · under validation',
    tone: 'border-amber-500/40 text-amber-300 bg-amber-500/10',
    what: 'INDEC income-generation account (compensation, mixed income, operating surplus, taxes, value added) as published, plus labeled references. The Marxian categories are shown as not available.',
  },
  {
    tab: 'Backtesting',
    status: 'Conventional account · under validation',
    tone: 'border-amber-500/40 text-amber-300 bg-amber-500/10',
    what: 'One quarter of the conventional account, checked against its accounting identity and an independent series, from frozen files.',
  },
  {
    tab: 'Cantillon & Fiscal',
    status: 'Experimental',
    tone: 'border-violet-500/40 text-violet-300 bg-violet-500/10',
    what: 'Fiscal and monetary indices. They mix observed series with modeled ones and have not been audited yet.',
  },
  {
    tab: 'Fiscal Redistribution',
    status: 'Experimental',
    tone: 'border-violet-500/40 text-violet-300 bg-violet-500/10',
    what: 'Fiscal flows regrouped for comparison. They are not value categories; reproduction balances need the supply-and-use tables and are not built.',
  },
]

const SOURCES = [
  ['INDEC · Income-generation account by industry (distribution 323.1)', 'datos.gob.ar', 'Quarterly 2016-Q1 to 2026-Q2, frozen as published'],
  ['INDEC · Income generation and labor input by industry (serie_cgi, Oct-2026 edition)', 'indec.gob.ar', 'Hours and jobs by industry'],
  ['INDEC · Output and value added (sh_VBP_VAB, Sep-2026 edition)', 'indec.gob.ar', 'Annual 2024: output and intermediate consumption'],
  ['INDEC · Supply and demand (sh_oferta_demanda, Sep-2026 edition)', 'indec.gob.ar', 'GDP at market prices and taxes on products'],
  ['INDEC · Permanent Household Survey (EPH), microdata', 'indec.gob.ar', 'Labor-market and reserve-army indicators'],
  ['INDEC · Supply and use tables 2018 (COU)', 'indec.gob.ar', 'Experimental tab only'],
  ['BCRA · Statistics API', 'bcra.gob.ar', 'Live monetary indicators, experimental tab only'],
]

export default function AboutView() {
  return (
    <div data-testid={ABOUT.page} className="container mx-auto px-4 py-6 max-w-5xl space-y-8">
      <header>
        <div className="text-[10px] font-mono tracking-[0.3em] uppercase text-amber-400/80 mb-1">About // Methodology</div>
        <h1 className="text-2xl font-mono font-bold tracking-wider text-amber-300">What this dashboard is, and what it is not</h1>
        <p className={`${P} mt-3`}>
          {SIGLA}, <span lang="es">{NOMBRE}</span> (Marxist Institute of Statistics and Censuses), is an independent
          project with no relation to INDEC, Argentina&apos;s official statistics institute, or to any government agency. It is
          an open dashboard that builds Argentina&apos;s national accounts step by step, starting from INDEC data as
          published. The first step is a conventional reference account for 2024-Q1, reproducible from frozen files.
          Marxian value categories come later, once the decisions that define them are approved. Until then they are
          shown as <span className="text-slate-100">not available</span>, never as a number.
        </p>
      </header>

      <section>
        <h2 className={H2}>What each tab shows</h2>
        <table data-testid={ABOUT.statusTable} className="w-full border-collapse font-mono text-[11px]">
          <thead>
            <tr className="text-left text-muted-foreground uppercase tracking-wider">
              <th className="py-1.5 pr-3 border-b border-border/60 font-normal">Tab</th>
              <th className="py-1.5 pr-3 border-b border-border/60 font-normal">Status</th>
              <th className="py-1.5 border-b border-border/60 font-normal">What it shows</th>
            </tr>
          </thead>
          <tbody>
            {STATUS.map((r) => (
              <tr key={r.tab} className="align-top">
                <td className="py-2 pr-3 text-slate-200 whitespace-nowrap">{r.tab}</td>
                <td className="py-2 pr-3">
                  <span className={`inline-block px-1.5 py-0.5 rounded-sm border text-[9px] uppercase tracking-wider whitespace-nowrap ${r.tone}`}>{r.status}</span>
                </td>
                <td className="py-2 text-slate-400 leading-relaxed">{r.what}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>

      <section>
        <h2 className={H2}>Why c, v, s and the ratios show «not available»</h2>
        <div className={`${P} space-y-2`}>
          <p>
            Constant capital, variable capital and surplus value are not residuals of the national accounts. Constant
            capital needs intermediate consumption plus the wear of fixed capital. Variable capital and surplus value
            need to separate productive from unproductive labor and to decide how mixed income, taxes and employer
            contributions are treated. The rate of profit needs the capital advanced (fixed-capital stock, inventories
            and turnover), not annual flows.
          </p>
          <p>
            Those decisions are documented and taken by the project&apos;s reviewers before anything is computed. The
            agreed criterion counts taxes on products, such as VAT and export duties, once and net of subsidies, as part of
            surplus value. It is not applied yet, so no figure here includes them. Income tax is not added: it is already
            inside profits. How to treat the inflation tax is still under discussion.
          </p>
        </div>
      </section>

      <section>
        <h2 className={H2}>How to read the numbers</h2>
        <ul className={`${P} list-disc pl-5 space-y-1`}>
          <li>Quarterly values are annualized, as INDEC publishes them. A period level is the average of its quarters, never their sum.</li>
          <li>Values are in current pesos, not deflated. Averages over long periods with high inflation are hard to read; compare shares, not levels.</li>
          <li>When the data cover only part of a period (INDEC&apos;s account starts in 2016-Q1), the card says how many quarters it covers.</li>
          <li>Intermediate consumption and gross operating surplus are labeled references: the first does not exhaust constant capital, the second is not surplus value.</li>
          <li>The adjusted labor share with α is a scenario (α = 0, 0.5 or 1), not variable capital.</li>
        </ul>
      </section>

      <section data-testid={ABOUT.sources}>
        <h2 className={H2}>Sources</h2>
        <p className={`${P} mb-3`}>
          Every source of the reference account is a fixed file with its SHA-256 hash, checked before each use. The
          engines download nothing while the app runs, so a revision by INDEC never changes a number in silence:
          adopting a new edition is an explicit, documented decision. The only live data is the BCRA ticker of the
          experimental Cantillon &amp; Fiscal tab.
        </p>
        <table className="w-full border-collapse font-mono text-[11px]">
          <tbody>
            {SOURCES.map(([name, where, use]) => (
              <tr key={name} className="align-top border-b border-border/40">
                <td className="py-1.5 pr-3 text-slate-200">{name}</td>
                <td className="py-1.5 pr-3 text-slate-500 whitespace-nowrap">{where}</td>
                <td className="py-1.5 text-slate-400">{use}</td>
              </tr>
            ))}
          </tbody>
        </table>
        <p className="mt-3 text-[10px] font-mono text-slate-500 leading-relaxed">
          Source: Instituto Nacional de Estadística y Censos (INDEC), www.indec.gob.ar, and Banco Central de la
          República Argentina (BCRA). INDEC publications may be reproduced with attribution of the source; data on
          datos.gob.ar can be reused freely citing the source. The calculations and any errors are this project&apos;s, not
          INDEC&apos;s or BCRA&apos;s.
        </p>
      </section>

      <section data-testid={ABOUT.disclaimer} className="rounded-sm border border-border/60 bg-black/20 px-4 py-3">
        <h2 className={H2}>Disclaimer</h2>
        <p className={P}>
          This is independent research, not official statistics and not financial, investment or policy advice. Figures
          marked experimental are exploratory. Numbers may change as decisions are approved or sources are updated;
          each change is documented.
        </p>
      </section>
    </div>
  )
}
