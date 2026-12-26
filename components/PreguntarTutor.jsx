'use client'

// Abre el tutor con una pregunta ya escrita, sin enviarla. Se ve solo si el tutor está habilitado (StudyChat marca <html>).
import { GraduationCap } from 'lucide-react'
import { useDashboard } from '@/lib/dashboard-context'
import { INICIO } from '@/lib/constants/testIds'
import { TEXTOS_TUTOR } from '@/lib/textos/tutor'

export default function PreguntarTutor({ pregunta }) {
  const { idioma } = useDashboard()
  return (
    <button type="button" data-testid={INICIO.askTutor}
      onClick={() => window.dispatchEvent(new CustomEvent('tutor:preguntar', { detail: pregunta }))}
      className="hidden min-h-[44px] items-center gap-2 rounded border border-amber-700/70 px-4 text-left text-[15px] text-amber-300 hover:bg-amber-500/10 [html[data-tutor]_&]:inline-flex">
      <GraduationCap className="h-4 w-4 shrink-0" aria-hidden="true" /> {TEXTOS_TUTOR[idioma].preguntar}
    </button>
  )
}
