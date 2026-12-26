// Acceso al chat: código compartido del equipo y topes de uso. Los contadores viven en memoria, por instancia
// (Cloud Run tiene como máximo 2): frenan el abuso, no son un tope exacto de gasto. Para eso está la alerta de presupuesto.
import { createHash, timingSafeEqual } from 'crypto'

const huella = (s) => createHash('sha256').update(String(s)).digest()
// El navegador manda el código con encodeURIComponent: una cabecera no admite tildes ni eñes.
export function codigoValido(dado, esperado) {
  if (!dado || !esperado) return false
  let codigo
  try { codigo = decodeURIComponent(dado) } catch { return false }
  return timingSafeEqual(huella(codigo), huella(esperado.trim()))
}

export function crearTope(maximo, ventanaMs, ahora = Date.now) {
  let desde = ahora()
  let usados = 0
  const vigente = () => {
    if (ahora() - desde >= ventanaMs) { desde = ahora(); usados = 0 }
    return usados < maximo
  }
  return { vigente, sumar: () => { vigente(); usados += 1 } }
}

export const MAX_MENSAJES = 20
export const MAX_CARACTERES = 2000
const MAX_CARACTERES_TUTOR = 12000

// Devuelve { mensajes } o { error }. El último mensaje tiene que ser de la persona.
export function validarMensajes(entrada) {
  if (!Array.isArray(entrada) || !entrada.length) return { error: 'falta el mensaje' }
  const mensajes = entrada.slice(-MAX_MENSAJES)
  while (mensajes.length && mensajes[0]?.rol !== 'persona') mensajes.shift()
  for (const m of mensajes) {
    if (!['persona', 'tutor'].includes(m?.rol) || typeof m.texto !== 'string' || !m.texto.trim()) {
      return { error: 'mensaje con formato inválido' }
    }
    if (m.texto.length > (m.rol === 'persona' ? MAX_CARACTERES : MAX_CARACTERES_TUTOR)) {
      return { error: `el mensaje supera los ${MAX_CARACTERES} caracteres` }
    }
  }
  if (mensajes.at(-1)?.rol !== 'persona') return { error: 'falta el mensaje' }
  return { mensajes: mensajes.map(({ rol, texto }) => ({ rol, texto })) }
}
