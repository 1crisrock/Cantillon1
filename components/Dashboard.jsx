'use client'

// Contenedor que muestra la pestaña activa. Inicio, About y Marxian Accounts (si el servidor trajo sus datos) se arman
// en el servidor, así los pueden leer buscadores y asistentes sin ejecutar JavaScript. Las demás esperan al navegador.
// Import estático a propósito: los chunks de next/dynamic fallaban detrás del proxy de preview.

import { useEffect, useState } from 'react'
import { useDashboard } from '@/lib/dashboard-context'
import { VISTAS_LEGIBLES, VISTAS_TRADUCIDAS } from '@/lib/vistas'
import { RELEASE } from '@/lib/constants/testIds'
import Medicion from '@/components/Medicion'
import InicioView from '@/components/InicioView'
import CantillonDashboard from '@/components/CantillonDashboard'
import MarxianView from '@/components/MarxianView'
import ReproductionView from '@/components/ReproductionView'
import BacktestingView from '@/components/BacktestingView'
import AboutView from '@/components/AboutView'

const VIEW_COMPONENTS = {
  inicio: InicioView,
  cantillon: CantillonDashboard,
  marxian: MarxianView,
  reproduction: ReproductionView,
  backtest: BacktestingView,
  about: AboutView,
}
export default function Dashboard({ vistaInicial, cuentas = null }) {
  const { idioma, view, setView, t } = useDashboard()
  const [mounted, setMounted] = useState(false)

  // La vista de la dirección manda solo al cargar; después la cambian los enlaces.
  useEffect(() => {
    setView(vistaInicial)
    setMounted(true)
  }, []) // eslint-disable-line react-hooks/exhaustive-deps

  const actual = mounted ? view : vistaInicial
  const enServidor = VISTAS_LEGIBLES.includes(actual) && (actual !== 'marxian' || cuentas)
  const ActiveView = VIEW_COMPONENTS[actual] || InicioView

  return (
    <div className="min-h-screen bg-background text-foreground scanline relative">
      {!VISTAS_TRADUCIDAS.includes(actual) && (
        <p data-testid={RELEASE.untranslatedNote} className="container mx-auto px-4 pt-4 text-[13px] text-slate-400">{t.sinTraducir}</p>
      )}
      {mounted && <Medicion vista={actual} idioma={idioma} />}
      {(mounted || enServidor) && <ActiveView {...(actual === 'marxian' ? { cuentas } : {})} />}
    </div>
  )
}
