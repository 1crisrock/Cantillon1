'use client'

// Enlace a una pestaña. Es un <a href> real: funciona sin JavaScript, se puede abrir en otra pestaña del
// navegador y lo siguen los buscadores. Con un clic común cambia la vista sin recargar.

import { forwardRef } from 'react'
import { useRouter } from 'next/navigation'
import { useDashboard } from '@/lib/dashboard-context'
import { rutaVista } from '@/lib/vistas'

const VistaLink = forwardRef(function VistaLink({ vista, children, onClick, ...resto }, ref) {
  const { setView, idioma } = useDashboard()
  const router = useRouter()
  return (
    <a
      ref={ref}
      href={rutaVista(vista, idioma)}
      onClick={(e) => {
        onClick?.(e) // lo usa el menú «Experimental» para cerrarse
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
})

export default VistaLink
