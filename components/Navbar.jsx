'use client'

// Sticky top navbar. Each tab is a real link (VistaLink) that also switches the view without reloading.

import { useEffect, useState } from 'react'
import { ChevronDown, FlaskConical, Landmark, Radio } from 'lucide-react'
import { DropdownMenu, DropdownMenuContent, DropdownMenuItem, DropdownMenuTrigger } from '@/components/ui/dropdown-menu'
import { DASHBOARD_VIEWS, useDashboard } from '@/lib/dashboard-context'
import { RELEASE } from '@/lib/constants/testIds'
import VistaLink from '@/components/VistaLink'
import CambiarIdioma from '@/components/CambiarIdioma'
import { SIGLA } from '@/lib/constants/marca'

function useUtcClock() {
  const [tick, setTick] = useState('')
  useEffect(() => {
    const t = setInterval(
      () => setTick(new Date().toISOString().replace('T', ' ').substring(0, 19) + ' UTC'),
      1000,
    )
    return () => clearInterval(t)
  }, [])
  return tick
}

const clasePestana = (activa) => `inline-flex shrink-0 items-center whitespace-nowrap rounded-sm border px-3 py-1.5 font-mono text-[11px] uppercase tracking-wider transition-all ${
  activa ? 'border-amber-500/40 bg-amber-500/15 text-amber-300 glow-amber' : 'border-transparent text-slate-400 hover:text-slate-200'}`

// Las pestañas fuera de la cuenta validada van juntas y aparte. El panel se dibuja en un portal: el menú tiene scroll
// horizontal en celular y lo recortaría.
function MenuExperimental() {
  const { view, t } = useDashboard()
  const vistas = DASHBOARD_VIEWS.filter((v) => v.experimental)
  const actual = vistas.find((v) => v.id === view)
  return (
    <DropdownMenu modal={false}>
      <DropdownMenuTrigger data-testid={RELEASE.experimentalMenu} className={clasePestana(Boolean(actual))}>
        <FlaskConical className="mr-1.5 h-3 w-3" aria-hidden="true" />
        {t.menuExperimental}{actual ? `: ${t.vistas[actual.id]}` : ''}
        <ChevronDown className="ml-1 h-3 w-3" aria-hidden="true" />
      </DropdownMenuTrigger>
      <DropdownMenuContent align="end" className="z-[70] w-[280px] border-violet-500/40 bg-[#0a0e1a] p-1.5">
        <p data-testid={RELEASE.experimentalBadge} className="px-2 pb-2 pt-1 text-[12px] leading-snug text-violet-200">{t.experimental}</p>
        {vistas.map((v) => (
          <DropdownMenuItem key={v.id} asChild>
            <VistaLink vista={v.id} data-testid={`${RELEASE.navTab}-${v.id}`} aria-current={view === v.id ? 'page' : undefined}
              className={`min-h-[40px] cursor-pointer text-[14px] ${view === v.id ? 'text-amber-300' : 'text-slate-200'}`}>
              <span aria-hidden="true">{v.icon}</span> {t.vistas[v.id]}
            </VistaLink>
          </DropdownMenuItem>
        ))}
      </DropdownMenuContent>
    </DropdownMenu>
  )
}

export default function Navbar() {
  const { view, t } = useDashboard()
  const tick = useUtcClock()

  return (
    <header className="sticky top-0 z-50 border-b border-border/80 bg-[#0a0e1a]/95 backdrop-blur">
      <div className="container mx-auto px-4 h-12 flex items-center justify-between gap-4">
        {/* Brand */}
        <div className="flex items-center gap-3 shrink-0">
          <div className="w-8 h-8 rounded-sm bg-amber-500/10 border border-amber-500/40 flex items-center justify-center glow-amber">
            <Landmark className="w-4 h-4 text-amber-400" />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <div className="text-xs font-mono font-bold tracking-widest text-amber-300 uppercase text-glow">
                {SIGLA}
              </div>
            </div>
            <p className="hidden max-w-[170px] text-balance text-[10px] leading-tight text-muted-foreground sm:block">
              {t.nombre}
            </p>
          </div>
        </div>

        {/* Dashboard tabs */}
        <nav aria-label={t.secciones} className="flex min-w-0 items-center gap-1 overflow-x-auto no-scrollbar">
          {DASHBOARD_VIEWS.filter((v) => !v.experimental).map((v) => (
            <VistaLink key={v.id} vista={v.id} data-testid={`${RELEASE.navTab}-${v.id}`}
              aria-current={view === v.id ? 'page' : undefined} className={clasePestana(view === v.id)}>
              <span className="mr-1.5">{v.icon}</span>
              {t.vistas[v.id]}
            </VistaLink>
          ))}
          <MenuExperimental />
        </nav>

        <CambiarIdioma />

        {/* Session clock */}
        <div className="hidden 2xl:flex shrink-0 items-center gap-2 whitespace-nowrap text-[10px] font-mono">
          <span className="text-muted-foreground">{t.sesion.toUpperCase()}</span>
          <span className="text-slate-300 tabular">{tick}</span>
          <Radio className="w-3 h-3 text-emerald-400 blink" />
        </div>
      </div>
    </header>
  )
}
