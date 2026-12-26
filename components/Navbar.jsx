'use client'

// Sticky top navbar. Each tab is a real link (VistaLink) that also switches the view without reloading.

import { useEffect, useState } from 'react'
import { Landmark, Radio } from 'lucide-react'
import { DASHBOARD_VIEWS, useDashboard } from '@/lib/dashboard-context'
import { RELEASE } from '@/lib/constants/testIds'
import VistaLink from '@/components/VistaLink'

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

export default function Navbar() {
  const { view } = useDashboard()
  const tick = useUtcClock()

  return (
    <header className="sticky top-0 z-50 border-b border-border/80 bg-[#0a0e1a]/95 backdrop-blur">
      <div className="container mx-auto px-4 h-12 flex items-center justify-between gap-4">
        {/* Brand */}
        <div className="flex items-center gap-3 shrink-0">
          <div className="w-8 h-8 rounded-sm bg-amber-500/10 border border-amber-500/40 flex items-center justify-center glow-amber">
            <Landmark className="w-4 h-4 text-amber-400" />
          </div>
          <div className="hidden sm:block">
            <div className="flex items-center gap-2">
              <div className="text-xs font-mono font-bold tracking-widest text-amber-300 uppercase text-glow">
                Cantillon Tracker
              </div>
              <span className="px-1.5 py-0.5 rounded-sm text-[9px] font-mono uppercase tracking-wider border bg-emerald-500/10 text-emerald-400 border-emerald-500/30">
                Live
              </span>
            </div>
            <p className="text-[9px] font-mono text-muted-foreground uppercase tracking-wider">
              Wealth Transfer Intelligence
            </p>
          </div>
        </div>

        {/* Dashboard tabs */}
        <nav aria-label="Secciones" className="flex min-w-0 items-center gap-1 overflow-x-auto no-scrollbar">
          {DASHBOARD_VIEWS.map((v) => (
            <VistaLink
              key={v.id}
              vista={v.id}
              data-testid={`${RELEASE.navTab}-${v.id}`}
              aria-current={view === v.id ? 'page' : undefined}
              className={`relative inline-flex shrink-0 whitespace-nowrap items-center px-3 py-1.5 text-[11px] font-mono uppercase tracking-wider transition-all border rounded-sm ${
                view === v.id
                  ? 'bg-amber-500/15 text-amber-300 border-amber-500/40 glow-amber'
                  : 'text-slate-400 hover:text-slate-200 border-transparent'
              }`}
            >
              <span className="mr-1.5">{v.icon}</span>
              {v.label}
              {v.experimental && (
                <span
                  data-testid={`${RELEASE.experimentalBadge}-${v.id}`}
                  title="Experimental: outside the validated reference account"
                  className="ml-1.5 px-1 py-px rounded-sm border border-violet-500/40 bg-violet-500/10 text-[8px] tracking-wider text-violet-300"
                >
                  EXP
                </span>
              )}
            </VistaLink>
          ))}
        </nav>

        {/* Session clock */}
        <div className="hidden 2xl:flex shrink-0 items-center gap-2 whitespace-nowrap text-[10px] font-mono">
          <span className="text-muted-foreground">SESSION</span>
          <span className="text-slate-300 tabular">{tick}</span>
          <Radio className="w-3 h-3 text-emerald-400 blink" />
        </div>
      </div>
    </header>
  )
}
