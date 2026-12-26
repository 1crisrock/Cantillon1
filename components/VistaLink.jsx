'use client'

// Enlace a una pestaña. Es un <a href> real: funciona sin JavaScript, se puede abrir en otra pestaña del
// navegador y lo siguen los buscadores. Con un clic común cambia la vista sin recargar.

import { useRouter } from 'next/navigation'
import { useDashboard } from '@/lib/dashboard-context'
import { rutaVista } from '@/lib/vistas'

export default function VistaLink({ vista, children, ...resto }) {
  const { setView, idioma } = useDashboard()
  const router = useRouter()
  return (
    <a
      href={rutaVista(vista, idioma)}
      onClick={(e) => {
        if (e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return
        e.preventDefault()
        setView(vista)
        router.replace(rutaVista(vista, idioma), { scroll: false })
        window.scrollTo(0, 0)
      }}
      {...resto}
    >
      {children}
    </a>
  )
}
