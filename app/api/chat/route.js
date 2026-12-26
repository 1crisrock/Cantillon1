import { NextResponse } from 'next/server'
import { execFile } from 'child_process'
import { promisify } from 'util'
import PUENTE from '../../../python/puente_contrato.json'
import { codigoValido, crearTope, validarMensajes } from '@/lib/chat/acceso'
import { recortarDatos } from '@/lib/chat/datos'
import { FICHAS, leerFicha } from '@/lib/chat/fichas'
import { conversar } from '@/lib/chat/gemini'
import { instrucciones } from '@/lib/chat/instrucciones'
import { registrar } from '@/lib/medicion'

// Chat de estudio (docs/chat_estudio.md). Apagado si no está CHAT_ACCESS_CODE. No guarda las conversaciones.
const execFileAsync = promisify(execFile)
const DIA = 24 * 60 * 60 * 1000
const topeDiario = crearTope(Number(process.env.CHAT_DAILY_LIMIT) || 150, DIA)

const json = (data, status = 200) =>
  NextResponse.json(data, { status, headers: { 'Cache-Control': 'no-store' } })
const fallo = (tipo, mensaje, status) => json({ error: { tipo, mensaje } }, status)

async function consultarDatos({ periodo }) {
  if (!PUENTE.periods.includes(periodo)) return { error: 'período inválido', disponibles: PUENTE.periods }
  const { stdout } = await execFileAsync('python3', ['-m', 'python.serve', '--app', 'b', '--period', periodo], {
    cwd: process.cwd(),
    encoding: 'utf-8',
    timeout: 20000,
    maxBuffer: 64 * 1024 * 1024,
    env: { ...process.env, CANTILLON_PREFER_API: '0' },
  })
  return recortarDatos(JSON.parse(stdout))
}

const HERRAMIENTAS = {
  consultar_datos: {
    declaracion: {
      name: 'consultar_datos',
      description: 'Datos de la Argentina que muestra el tablero: cuenta de generación del ingreso del INDEC por trimestre '
        + '(salarios, ingreso mixto, excedente, valor agregado) y, desde 2024, mercado de trabajo de la EPH. Incluye qué no está disponible y por qué.',
      parameters: {
        type: 'OBJECT',
        properties: { periodo: { type: 'STRING', enum: PUENTE.periods, description: 'período de gobierno' } },
        required: ['periodo'],
      },
    },
    ejecutar: consultarDatos,
  },
  leer_ficha: {
    declaracion: {
      name: 'leer_ficha',
      description: `Criterio aprobado por el proyecto, con citas de página. ${Object.entries(FICHAS).map(([id, f]) => `${id}: ${f[1]}`).join('; ')}.`,
      parameters: {
        type: 'OBJECT',
        properties: { id: { type: 'STRING', enum: Object.keys(FICHAS) } },
        required: ['id'],
      },
    },
    ejecutar: ({ id }) => leerFicha(id),
  },
}

export async function GET() {
  return json({ habilitado: Boolean(process.env.CHAT_ACCESS_CODE) })
}

export async function POST(request) {
  const esperado = process.env.CHAT_ACCESS_CODE
  if (!esperado) return fallo('apagado', 'el chat no está habilitado', 503)
  if (!codigoValido(request.headers.get('x-chat-code'), esperado)) {
    return fallo('codigo_invalido', 'código de acceso incorrecto', 401)
  }

  let cuerpo
  try { cuerpo = await request.json() } catch { return fallo('formato', 'el pedido no es JSON', 400) }
  const { mensajes, error } = validarMensajes(cuerpo?.mensajes)
  if (error) return fallo('formato', error, 400)
  if (!topeDiario.vigente()) return fallo('tope_diario', 'se alcanzó el tope de preguntas de hoy', 429)
  topeDiario.sumar()

  const periodo = PUENTE.periods.includes(cuerpo.periodo) ? cuerpo.periodo : PUENTE.defaults.period
  registrar({ evento: 'tutor', idioma: cuerpo.idioma === 'en' ? 'en' : 'es' }) // que hubo una pregunta, nunca cuál
  try {
    const r = await conversar({
      sistema: instrucciones({ pantalla: String(cuerpo.pantalla || ''), periodo, idioma: cuerpo.idioma === 'en' ? 'en' : 'es' }),
      mensajes,
      herramientas: HERRAMIENTAS,
      signal: AbortSignal.timeout(50000), // Firebase Hosting corta a los 60 s
    })
    return json({
      texto: r.texto,
      cortado: r.cortado,
      // Para que la persona pueda contrastar: qué se consultó y qué devolvió.
      consultas: r.consultas.map((c) => c.herramienta === 'leer_ficha'
        ? { tipo: 'ficha', id: c.args.id, tema: c.resultado.tema || null }
        : { tipo: 'datos', periodo: c.args.periodo, datos: c.resultado }),
    })
  } catch (e) {
    console.error('chat', String(e?.message || e).slice(0, 1000))
    const tarde = e?.name === 'TimeoutError'
    return fallo(tarde ? 'tiempo_agotado' : 'modelo', tarde ? 'la respuesta tardó demasiado: probá de nuevo' : 'el tutor no pudo responder: probá de nuevo', tarde ? 504 : 502)
  }
}

export const dynamic = 'force-dynamic'
