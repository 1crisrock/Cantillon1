'use client'

// Global dashboard shell state shared across the three dashboard tabs
// (Cantillon & Fiscal / Marxian Accounts / Integrated Reproduction).
// Owned once in app/layout.js, consumed via useDashboard().

import { createContext, useContext, useMemo, useState } from 'react'
import { ShieldCheck } from 'lucide-react'
import { VISTA_INICIAL } from '@/lib/vistas'

export const DASHBOARD_PERIODS = [
  { id: 'milei',     label: 'Milei',              sub: 'Dec 2023 - 2026' },
  { id: 'fernandez', label: 'Massa/Fernández',    sub: 'Dec 2019 - Dec 2023' },
  { id: 'macri',     label: 'Macri',              sub: 'Dec 2015 - Dec 2019' },
  { id: 'kirchner',  label: 'Cristina Kirchner',  sub: 'May 2003 - Dec 2015' },
  { id: 'all',       label: 'Composite',          sub: 'Full 2003-2026' },
]

// Orden: primero lo que está en validación, al final lo experimental. Los ids viven en lib/vistas.js.
export const DASHBOARD_VIEWS = [
  { id: 'inicio',        label: 'Inicio',                   icon: '📖' },
  { id: 'marxian',       label: 'Marxian Accounts',         icon: '🛠️' },
  // Icon is a React element (Navbar renders v.icon verbatim) — lucide audit shield.
  { id: 'backtest',      label: 'Backtesting',              icon: <ShieldCheck size={12} aria-hidden="true" /> },
  { id: 'about',         label: 'About',                    icon: 'ℹ️' },
  // experimental: published but outside the validated reference account (Hito A) — IMD-43.
  { id: 'cantillon',     label: 'Cantillon & Fiscal',       icon: '🏛️', experimental: true },
  { id: 'reproduction',  label: 'Fiscal Redistribution',    icon: '🔄', experimental: true },
]

const DashboardContext = createContext(null)

export function DashboardProvider({ children }) {
  const [view, setView] = useState(VISTA_INICIAL)
  const [period, setPeriod] = useState('milei')
  const [mode, setMode] = useState('nominal') // 'nominal' | 'usd' (USD/ARS parity toggle)
  const [realTerm, setRealTerm] = useState(100) // 0..100 real-term normalization %

  const value = useMemo(
    () => ({
      view, setView,
      period, setPeriod,
      mode, setMode,
      realTerm, setRealTerm,
    }),
    [view, period, mode, realTerm],
  )

  return <DashboardContext.Provider value={value}>{children}</DashboardContext.Provider>
}

export function useDashboard() {
  const ctx = useContext(DashboardContext)
  if (!ctx) throw new Error('useDashboard must be used within <DashboardProvider>')
  return ctx
}
