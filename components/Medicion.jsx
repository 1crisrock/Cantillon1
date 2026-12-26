'use client'

// Avisa qué pestaña se abrió, sin cookies ni identificadores. Espera un segundo: así no cuenta el paso por la portada
// cuando se redirige al otro idioma, ni las pestañas que se cruzan de largo.

import { useEffect } from 'react'

let entrada = true // la primera pestaña de esta carga; se pierde al recargar, a propósito

function origen() {
  try {
    const h = document.referrer ? new URL(document.referrer).hostname : ''
    return h === window.location.hostname ? '' : h // solo el sitio, nunca la página
  } catch { return '' }
}

export default function Medicion({ vista, idioma }) {
  useEffect(() => {
    const t = setTimeout(() => {
      const cuerpo = JSON.stringify({ vista, idioma, entrada, origen: entrada ? origen() : '' })
      entrada = false
      fetch('/api/medicion', { method: 'POST', body: cuerpo, keepalive: true, credentials: 'omit' }).catch(() => {})
    }, 1000)
    return () => clearTimeout(t)
  }, [vista, idioma])
  return null
}
