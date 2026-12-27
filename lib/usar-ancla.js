'use client'

import { useEffect } from 'react'
import { ANCLAS } from '@/lib/anclas'

// Lleva a la sección que pide la dirección. El navegador solo no alcanza: varias secciones se cargan después y corren a las demás.
// Se acomoda mientras la página cambia de alto y se detiene apenas quien lee hace algo, o a los 20 segundos.
export function useAncla() {
  useEffect(() => {
    const id = window.location.hash.slice(1)
    if (!Object.values(ANCLAS).includes(id)) return undefined
    const ir = () => document.getElementById(id)?.scrollIntoView({ block: 'start' })
    const mirar = new ResizeObserver(ir)
    const gestos = ['wheel', 'touchstart', 'pointerdown', 'keydown']
    const parar = () => {
      mirar.disconnect()
      clearTimeout(reloj)
      gestos.forEach((g) => window.removeEventListener(g, parar))
    }
    const reloj = setTimeout(parar, 20000)
    gestos.forEach((g) => window.addEventListener(g, parar, { passive: true }))
    mirar.observe(document.body)
    ir()
    return parar
  }, [])
}
