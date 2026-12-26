'use client'

// Global dashboard shell state shared across the three dashboard tabs
// (Cantillon & Fiscal / Marxian Accounts / Integrated Reproduction).
// Owned once in app/layout.js, consumed via useDashboard().

import { createContext, useContext, useMemo, useState } from 'react'
import { ShieldCheck } from 'lucide-react'
import { IDIOMAS, VISTA_INICIAL } from '@/lib/vistas'
import { COMUN } from '@/lib/textos/comun'

// Los nombres de períodos y pestañas están en lib/textos/comun.js.
export const DASHBOARD_PERIODS = [
  'milei', 'fernandez', 'macri', 'kirchner', 'all',
]

// Orden: primero lo que está en validación, al final lo experimental. Los ids viven en lib/vistas.js.
export const DASHBOARD_VIEWS = [
  { id: 'inicio',        icon: '📖' },
  { id: 'marxian',       icon: '🛠️' },
  // Icon is a React element (Navbar renders v.icon verbatim) — lucide audit shield.
  { id: 'backtest',      icon: <ShieldCheck size={12} aria-hidden="true" /> },
  { id: 'about',         icon: 'ℹ️' },
  // experimental: published but outside the validated reference account (Hito A) — IMD-43.
  { id: 'cantillon',     icon: '🏛️', experimental: true },
  { id: 'reproduction',  icon: '🔄', experimental: true },
]

const DashboardContext = createContext(null)

export function DashboardProvider({ idioma = IDIOMAS[0], children }) {
  const [view, setView] = useState(VISTA_INICIAL)
  const [period, setPeriod] = useState('milei')
  const [mode, setMode] = useState('nominal') // 'nominal' | 'usd' (USD/ARS parity toggle)
  const [realTerm, setRealTerm] = useState(100) // 0..100 real-term normalization %

  const value = useMemo(
    () => ({
      idioma, t: COMUN[idioma],
      view, setView,
      period, setPeriod,
      mode, setMode,
      realTerm, setRealTerm,
    }),
    [idioma, view, period, mode, realTerm],
  )

  return <DashboardContext.Provider value={value}>{children}</DashboardContext.Provider>
}

export function useDashboard() {
  const ctx = useContext(DashboardContext)
  if (!ctx) throw new Error('useDashboard must be used within <DashboardProvider>')
  return ctx
}
