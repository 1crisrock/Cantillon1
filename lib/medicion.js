// Estadísticas de uso sin datos personales (Cristian, 26-dic-2026). Cada visita se reduce a etiquetas de listas cerradas
// y se escribe en el registro de Cloud Run, donde Google Cloud las cuenta (scripts/estadisticas_gcp.sh).
// Nunca se registra la IP, el navegador completo, la dirección de origen ni texto escrito por la persona.
import { IDIOMAS, VISTAS } from './vistas.js'

const ORIGENES = {
  google: /(^|\.)google\.(com?\.)?[a-z]{2,3}$/, bing: /(^|\.)bing\.com$/, duckduckgo: /(^|\.)duckduckgo\.com$/,
  x: /(^|\.)(x\.com|twitter\.com|t\.co)$/, facebook: /(^|\.)(facebook\.com|fb\.me)$/, instagram: /(^|\.)instagram\.com$/,
  whatsapp: /(^|\.)(whatsapp\.com|wa\.me)$/, telegram: /(^|\.)(telegram\.org|t\.me)$/, linkedin: /(^|\.)(linkedin\.com|lnkd\.in)$/,
  youtube: /(^|\.)(youtube\.com|youtu\.be)$/, reddit: /(^|\.)reddit\.com$/, github: /(^|\.)github\.com$/,
  asistentes: /(^|\.)(chatgpt\.com|openai\.com|claude\.ai|perplexity\.ai|gemini\.google\.com|copilot\.microsoft\.com)$/,
}
const ROBOT = /bot|crawl|spider|slurp|preview|headless|lighthouse|facebookexternalhit|whatsapp\/|curl|wget|python|node/i

export function origenDe(host) {
  if (!host) return 'directo'
  const h = String(host).toLowerCase()
  if (ORIGENES.asistentes.test(h)) return 'asistentes' // antes que google: incluye gemini.google.com
  return Object.keys(ORIGENES).find((k) => ORIGENES[k].test(h)) || 'otro'
}

export function dispositivoDe(agente) {
  const a = String(agente || '')
  if (!a || ROBOT.test(a)) return null
  if (/ipad|tablet|android(?!.*mobile)/i.test(a)) return 'tableta'
  return /mobi|iphone|android/i.test(a) ? 'celular' : 'computadora'
}

// Devuelve las etiquetas a contar, o null si no es una visita de una persona. Todo valor sale de una lista cerrada.
export function visita(cuerpo, agente) {
  const dispositivo = dispositivoDe(agente)
  if (!dispositivo || !VISTAS.includes(cuerpo?.vista) || !IDIOMAS.includes(cuerpo?.idioma)) return null
  const entrada = cuerpo.entrada === true
  return {
    evento: 'visita', vista: cuerpo.vista, idioma: cuerpo.idioma, dispositivo,
    entrada: entrada ? 'si' : 'no', origen: entrada ? origenDe(cuerpo.origen) : 'interno',
  }
}

// Una línea JSON por evento: Cloud Logging la lee como jsonPayload.
export const registrar = (evento) => console.log(JSON.stringify({ message: `medicion ${evento.evento}`, ...evento }))
