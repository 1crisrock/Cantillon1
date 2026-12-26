'use client'

// Chat de estudio: panel lateral disponible en todas las pestañas. No es modal, para poder leer el tablero
// mientras se conversa. Se muestra solo si el servidor lo tiene habilitado. Ver docs/chat_estudio.md.

import { useEffect, useRef, useState } from 'react'
import { Check, Copy, GraduationCap, RotateCcw, Send, X } from 'lucide-react'
import { useDashboard } from '@/lib/dashboard-context'
import { CHAT } from '@/lib/constants/testIds'
import { textoPlano, tramos } from '@/lib/chat/formato'

const CLAVE = 'chat-code'
const SUGERENCIAS = [
  '¿Qué es la plusvalía y por qué acá figura como «no disponible»?',
  '¿Cómo cambió la parte de los asalariados en el valor agregado desde 2024?',
  '¿Por qué el trabajo de un cajero de supermercado se considera improductivo?',
  '¿Qué es el ejército industrial de reserva y cómo se mide con la EPH?',
]

const guardado = () => { try { return sessionStorage.getItem(CLAVE) || '' } catch { return '' } }
const guardar = (v) => { try { v ? sessionStorage.setItem(CLAVE, v) : sessionStorage.removeItem(CLAVE) } catch { /* sin almacenamiento */ } }

// Markdown mínimo a elementos de React (nunca HTML crudo): párrafos, listas, negrita y cursiva.
function conEstilo(texto) {
  return tramos(texto).map((t, i) => {
    if (t.estilo === 'negrita') return <strong key={i} className="text-slate-50">{t.texto}</strong>
    if (t.estilo === 'cursiva') return <em key={i}>{t.texto}</em>
    return t.texto
  })
}
function Texto({ children }) {
  const bloques = []
  for (const linea of children.split('\n')) {
    const vineta = linea.match(/^\s*[-*•]\s+(.*)/)
    const numero = linea.match(/^\s*\d+[.)]\s+(.*)/)
    const tipo = vineta ? 'ul' : numero ? 'ol' : 'p'
    const contenido = (vineta || numero)?.[1] ?? linea.replace(/^#+\s*/, '').trim()
    if (!contenido) continue
    const ultimo = bloques.at(-1)
    if (tipo !== 'p' && ultimo?.tipo === tipo) ultimo.items.push(contenido)
    else bloques.push({ tipo, items: [contenido] })
  }
  return bloques.map((b, i) => {
    if (b.tipo === 'p') return <p key={i}>{conEstilo(b.items[0])}</p>
    const Lista = b.tipo
    return (
      <Lista key={i} className={`${b.tipo === 'ul' ? 'list-disc' : 'list-decimal'} pl-5 space-y-1`}>
        {b.items.map((t, j) => <li key={j}>{conEstilo(t)}</li>)}
      </Lista>
    )
  })
}

const dec = (x) => (typeof x === 'number' ? `${x.toLocaleString('es-AR', { maximumFractionDigits: 1 })} %` : '—')

function Copiar({ texto }) {
  const [estado, setEstado] = useState(null) // null | 'ok' | 'error'
  useEffect(() => {
    if (!estado) return undefined
    const t = setTimeout(() => setEstado(null), 2500)
    return () => clearTimeout(t)
  }, [estado])
  async function copiar() {
    try { await navigator.clipboard.writeText(textoPlano(texto)); setEstado('ok') } catch { setEstado('error') }
  }
  const Icono = estado === 'ok' ? Check : Copy
  return (
    <button data-testid={CHAT.copyButton} type="button" onClick={copiar}
      className="mt-2 inline-flex items-center gap-1.5 rounded-sm border border-border/70 px-2 py-1 text-[12px] text-slate-300 hover:border-amber-500/50 hover:text-slate-100">
      <Icono className="h-3.5 w-3.5" aria-hidden="true" />
      <span aria-live="polite">{estado === 'ok' ? 'Copiada' : estado === 'error' ? 'No se pudo copiar: seleccioná el texto' : 'Copiar respuesta'}</span>
    </button>
  )
}

// Lo que el tutor consultó, tal como lo devolvió el tablero: sirve para contrastar la respuesta.
function Consultas({ consultas }) {
  if (!consultas?.length) {
    return <p className="mt-2 text-[11px] text-slate-500">Explicación general: no consultó datos ni fichas del proyecto.</p>
  }
  return (
    <details data-testid={CHAT.sources} className="mt-2 text-[11px] text-slate-400">
      <summary className="cursor-pointer text-cyan-300 hover:text-cyan-200">Qué consultó para responder</summary>
      <div className="mt-2 space-y-3 border-l border-border/60 pl-3">
        {consultas.map((c, i) => {
          if (c.tipo === 'ficha') return <p key={i}>Ficha {c.id}{c.tema ? `: ${c.tema}` : ''}</p>
          const partes = c.datos?.cuenta_convencional?.participaciones_pct
          const cgi = partes?.por_trimestre || []
          const eph = Object.fromEntries((c.datos?.mercado_de_trabajo?.por_trimestre || []).map((r) => [r.q.replace('-Q', '-T'), r]))
          return (
            <div key={i}>
              <p className="mb-1">INDEC, período {c.periodo}{cgi.length ? ` (${partes.periodo.desde} a ${partes.periodo.hasta})` : ': sin datos de la cuenta'}</p>
              {cgi.length > 0 && (
                <div className="max-h-48 overflow-y-auto">
                  <table className="w-full tabular">
                    <thead><tr className="text-left text-slate-500">
                      <th className="font-normal pr-2">Trimestre</th><th className="font-normal pr-2">RTA / VAB</th>
                      <th className="font-normal pr-2">Desempleo</th><th className="font-normal">Informalidad</th>
                    </tr></thead>
                    <tbody>{cgi.map((r) => (
                      <tr key={r.trimestre}><td className="pr-2">{r.trimestre}</td><td className="pr-2">{dec(r.rta)}</td>
                        <td className="pr-2">{dec(eph[r.trimestre]?.tasa_desempleo)}</td><td>{dec(eph[r.trimestre]?.tasa_informalidad)}</td></tr>
                    ))}
                    {partes?.por_anio.map((a) => (
                      <tr key={a.anio} className="text-slate-300"><td className="pr-2">{a.anio}{a.completo ? '' : ' (parcial)'}</td>
                        <td className="pr-2">{dec(a.rta)}</td><td /><td /></tr>
                    ))}</tbody>
                  </table>
                </div>
              )}
            </div>
          )
        })}
      </div>
    </details>
  )
}

export default function StudyChat() {
  const { view, period } = useDashboard()
  const [habilitado, setHabilitado] = useState(false)
  const [abierto, setAbierto] = useState(false)
  const [codigo, setCodigo] = useState('')
  const [borradorCodigo, setBorradorCodigo] = useState('')
  const [mensajes, setMensajes] = useState([])
  const [texto, setTexto] = useState('')
  const [esperando, setEsperando] = useState(false)
  const [error, setError] = useState(null)
  const fin = useRef(null)
  const pedido = useRef(null)

  useEffect(() => {
    setCodigo(guardado())
    fetch('/api/chat').then((r) => r.json()).then((d) => setHabilitado(Boolean(d.habilitado))).catch(() => {})
    return () => pedido.current?.abort()
  }, [])
  // Inicio puede abrir el panel con una pregunta escrita (PreguntarTutor); la envía la persona.
  useEffect(() => {
    if (!habilitado) return undefined
    const abrir = (e) => { setAbierto(true); setTexto(String(e.detail || '')) }
    document.documentElement.dataset.tutor = ''
    window.addEventListener('tutor:preguntar', abrir)
    return () => { delete document.documentElement.dataset.tutor; window.removeEventListener('tutor:preguntar', abrir) }
  }, [habilitado])
  useEffect(() => { fin.current?.scrollIntoView({ block: 'end' }) }, [mensajes, esperando, error])

  async function enviar(contenido) {
    const limpio = contenido.trim()
    if (!limpio || esperando) return
    const siguientes = [...mensajes, { rol: 'persona', texto: limpio }]
    setMensajes(siguientes); setTexto(''); setError(null); setEsperando(true)
    const control = new AbortController()
    pedido.current = control
    // Si falla, la pregunta vuelve al campo para no perderla.
    const deshacer = (mensaje) => { setMensajes(mensajes); setTexto(limpio); setError(mensaje) }
    try {
      const r = await fetch('/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', 'x-chat-code': encodeURIComponent(codigo) },
        body: JSON.stringify({ mensajes: siguientes.map(({ rol, texto: t }) => ({ rol, texto: t })), pantalla: view, periodo: period }),
        signal: control.signal,
      })
      const d = await r.json().catch(() => null)
      if (r.status === 401) { guardar(''); setCodigo('') }
      if (!r.ok || !d?.texto) return deshacer(d?.error?.mensaje || 'No hubo respuesta. Probá de nuevo.')
      setMensajes([...siguientes, { rol: 'tutor', texto: d.texto, consultas: d.consultas, cortado: d.cortado }])
    } catch {
      if (!control.signal.aborted) deshacer('No se pudo conectar. Probá de nuevo.')
    } finally {
      if (pedido.current === control) setEsperando(false)
    }
  }

  function nueva() {
    pedido.current?.abort()
    pedido.current = null
    setMensajes([]); setError(null); setEsperando(false)
  }

  if (!habilitado) return null
  if (!abierto) {
    return (
      <button data-testid={CHAT.openButton} onClick={() => setAbierto(true)}
        className="fixed bottom-5 right-5 z-50 inline-flex items-center gap-2 rounded-sm border border-amber-500/50 bg-[#0a0e1a] px-4 py-2.5 text-[13px] text-amber-300 shadow-lg hover:bg-amber-500/15">
        <GraduationCap className="h-4 w-4" aria-hidden="true" /> Estudiar con el tutor
      </button>
    )
  }

  return (
    <aside data-testid={CHAT.panel} lang="es" aria-label="Tutor de marxismo cuantitativo"
      className="fixed inset-y-0 right-0 z-[60] flex w-full flex-col border-l border-border bg-[#0a0e1a] shadow-2xl sm:w-[430px]">
      <header className="flex items-center justify-between border-b border-border/80 px-4 py-3">
        <div>
          <h2 className="text-[14px] font-bold text-amber-300">Tutor de marxismo cuantitativo</h2>
          <p className="text-[11px] text-slate-400">En prueba. Puede equivocarse: contrastá con las fuentes.</p>
        </div>
        <div className="flex gap-1">
          {mensajes.length > 0 && (
            <button data-testid={CHAT.newButton} onClick={nueva} aria-label="Empezar otra conversación" title="Empezar otra conversación"
              className="p-2 text-slate-400 hover:text-slate-100"><RotateCcw className="h-4 w-4" /></button>
          )}
          <button data-testid={CHAT.closeButton} onClick={() => setAbierto(false)} aria-label="Cerrar" title="Cerrar"
            className="p-2 text-slate-400 hover:text-slate-100"><X className="h-4 w-4" /></button>
        </div>
      </header>

      {!codigo ? (
        <form className="space-y-3 p-4 text-[13px]" onSubmit={(e) => {
          e.preventDefault()
          const c = borradorCodigo.trim()
          if (c) { guardar(c); setCodigo(c); setBorradorCodigo(''); setError(null) }
        }}>
          <label htmlFor="chat-codigo" className="block text-slate-300">Esta prueba es solo para el equipo. Escribí el código de acceso.</label>
          <input id="chat-codigo" data-testid={CHAT.codeInput} type="password" autoComplete="off" autoFocus value={borradorCodigo}
            onChange={(e) => setBorradorCodigo(e.target.value)}
            className="w-full rounded-sm border border-border bg-black/30 px-3 py-2 text-slate-100 outline-none focus:border-amber-500/60" />
          <button data-testid={CHAT.codeSubmit} type="submit"
            className="rounded-sm border border-amber-500/50 px-4 py-2 text-amber-300 hover:bg-amber-500/15">Entrar</button>
          {error && <p data-testid={CHAT.error} role="alert" className="text-red-300">{error}</p>}
        </form>
      ) : (
        <>
          <div data-testid={CHAT.messages} aria-live="polite" className="flex-1 space-y-5 overflow-y-auto px-4 py-4 text-[14px] leading-relaxed">
            {!mensajes.length && (
              <div className="space-y-3">
                <p className="text-slate-300">Preguntá sobre la teoría o sobre los datos de la Argentina que muestra el tablero.</p>
                {SUGERENCIAS.map((s) => (
                  <button key={s} data-testid={CHAT.suggestion} onClick={() => enviar(s)}
                    className="block w-full rounded-sm border border-border/70 px-3 py-2 text-left text-[13px] text-slate-300 hover:border-amber-500/50 hover:text-slate-100">{s}</button>
                ))}
              </div>
            )}
            {mensajes.map((m, i) => m.rol === 'persona' ? (
              <p key={i} className="ml-8 whitespace-pre-wrap break-words rounded-sm bg-amber-500/10 px-3 py-2 text-slate-100">{m.texto}</p>
            ) : (
              <div key={i} className="text-slate-200">
                <div className="space-y-3 break-words"><Texto>{m.texto}</Texto></div>
                {m.cortado && <p className="mt-2 text-[12px] text-amber-300">La respuesta quedó cortada. Pedile que siga.</p>}
                <Copiar texto={m.texto} />
                <Consultas consultas={m.consultas} />
              </div>
            ))}
            {esperando && <p className="text-[13px] text-slate-400">Consultando y pensando la respuesta…</p>}
            {error && <p data-testid={CHAT.error} role="alert" className="text-[13px] text-red-300">{error}</p>}
            <div ref={fin} />
          </div>
          <form className="flex items-end gap-2 border-t border-border/80 p-3" onSubmit={(e) => { e.preventDefault(); enviar(texto) }}>
            <textarea data-testid={CHAT.input} aria-label="Tu pregunta" rows={2} maxLength={2000} value={texto} placeholder="Escribí tu pregunta"
              onChange={(e) => setTexto(e.target.value)}
              onKeyDown={(e) => { if (e.key === 'Enter' && !e.shiftKey && !e.nativeEvent.isComposing) { e.preventDefault(); enviar(texto) } }}
              className="flex-1 resize-none rounded-sm border border-border bg-black/30 px-3 py-2 text-[14px] text-slate-100 outline-none placeholder:text-slate-500 focus:border-amber-500/60" />
            <button data-testid={CHAT.sendButton} type="submit" disabled={esperando || !texto.trim()} aria-label="Enviar"
              className="rounded-sm border border-amber-500/50 p-2.5 text-amber-300 hover:bg-amber-500/15 disabled:opacity-40"><Send className="h-4 w-4" /></button>
          </form>
        </>
      )}
    </aside>
  )
}
