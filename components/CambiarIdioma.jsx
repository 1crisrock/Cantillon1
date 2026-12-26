'use client'

// ES | EN. Son enlaces reales a la misma pestaña en el otro idioma. La elección se recuerda y se aplica solo al entrar
// por la portada («/»): un enlace compartido siempre abre en el idioma en que se compartió.

import { useEffect } from 'react'
import { useDashboard } from '@/lib/dashboard-context'
import { RELEASE } from '@/lib/constants/testIds'
import { IDIOMAS, rutaVista } from '@/lib/vistas'

const CLAVE = 'idioma'
const NOMBRES = { es: 'Español', en: 'English' }

export default function CambiarIdioma() {
  const { idioma, view, t } = useDashboard()

  useEffect(() => {
    let elegido = null
    try { elegido = localStorage.getItem(CLAVE) } catch { /* sin almacenamiento */ }
    const { pathname, search, hash } = window.location
    if (pathname === '/' && !search && !hash && elegido !== idioma && IDIOMAS.includes(elegido)) {
      window.location.replace(rutaVista('inicio', elegido))
    }
  }, []) // eslint-disable-line react-hooks/exhaustive-deps

  return (
    <div role="group" aria-label={t.idioma} className="flex shrink-0 items-center rounded-sm border border-border text-[12px] font-mono">
      {IDIOMAS.map((i) => (
        <a key={i} href={rutaVista(view, i)} hrefLang={i} lang={i} title={NOMBRES[i]} aria-label={NOMBRES[i]}
          aria-current={i === idioma ? 'true' : undefined} data-testid={`${RELEASE.language}-${i}`}
          onClick={() => { try { localStorage.setItem(CLAVE, i) } catch { /* sin almacenamiento */ } }}
          className={`px-2.5 py-1.5 uppercase ${i === idioma ? 'bg-amber-500/15 text-amber-300' : 'text-slate-400 hover:text-slate-100'}`}>
          {i}
        </a>
      ))}
    </div>
  )
}
