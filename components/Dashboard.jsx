'use client'

// Contenedor que muestra la pestaña activa. Inicio y About son texto: se arman en el servidor, así los pueden
// leer buscadores y asistentes sin ejecutar JavaScript. Las demás dibujan gráficos (d3/recharts) y esperan al navegador.
// Import estático a propósito: los chunks de next/dynamic fallaban detrás del proxy de preview.

import { useEffect, useState } from 'react'
import { useDashboard } from '@/lib/dashboard-context'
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
const EN_SERVIDOR = ['inicio', 'about']

export default function Dashboard({ vistaInicial }) {
  const { view, setView } = useDashboard()
  const [mounted, setMounted] = useState(false)

  // La vista de la dirección manda solo al cargar; después la cambian los enlaces.
  useEffect(() => {
    setView(vistaInicial)
    setMounted(true)
  }, []) // eslint-disable-line react-hooks/exhaustive-deps

  const actual = mounted ? view : vistaInicial
  const ActiveView = VIEW_COMPONENTS[actual] || InicioView

  return (
    <div className="min-h-screen bg-background text-foreground scanline relative">
      {(mounted || EN_SERVIDOR.includes(actual)) && <ActiveView />}
    </div>
  )
}
