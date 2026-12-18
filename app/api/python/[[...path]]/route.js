import { NextResponse } from 'next/server'
import { execFile } from 'child_process'
import { promisify } from 'util'
import path from 'path'

const execFileAsync = promisify(execFile)

// Single source of truth for allowed values, defaults and ranges (H22, C7): shared with python/serve.py.
import PUENTE from '../../../../python/puente_contrato.json'

const { apps: APPS, periods: PERIODS, modes: MODES, sources: SOURCES, defaults: D, rangos: RANGOS } = PUENTE

function json(data, status = 200) {
  return NextResponse.json(data, {
    status,
    headers: {
      'Cache-Control': 'no-store',
      'Access-Control-Allow-Origin': '*',
    },
  })
}

function infoDoc() {
  return json({
    service: 'cantillon-python-bridge',
    engine: 'ready',
    endpoints: ['/api/python?app=a|b|c|cuenta|all', '/api/python/health'],
    apps: APPS,
    periods: PERIODS,
    modes: MODES,
    sources: SOURCES,
    defaults: D,
    ranges: RANGOS,
    params: PUENTE.descripcion,
  })
}

function invalid(mensaje) {
  return json({ error: { tipo: 'parametros_invalidos', mensaje } }, 400)
}

// Runs the Python engine bridge (python/serve.py) as a subprocess; python3 must be on PATH
// (the Dockerfile installs it). Handles /api/python (info), /api/python/health,
// /api/python?app=<id> and path-style /api/python/<id>.
export async function GET(request, { params }) {
  const p = await params
  const segments = p.path || []
  const url = new URL(request.url)
  const search = url.searchParams

  const app = search.get('app') || segments[0] || null
  if (!app || app === 'health') return infoDoc()
  const period = search.get('period') || D.period
  const mode = search.get('mode') || D.mode
  const source = search.get('source') || D.source
  const numbers = {
    accumulation_rate: Number(search.get('accumulation_rate') ?? D.accumulation_rate),
    real_term: Number(search.get('real_term') ?? D.real_term),
    imb_alpha: Number(search.get('imb_alpha') ?? D.imb_alpha),
  }

  // Cheap early rejection with the same lists Python uses; python/serve.py validates again and is authoritative.
  if (!APPS.includes(app)) return invalid(`app '${app}' no válida (${APPS.join('|')})`)
  if (!PERIODS.includes(period)) return invalid(`period '${period}' no válido (${PERIODS.join('|')})`)
  if (!MODES.includes(mode)) return invalid(`mode '${mode}' no válido (${MODES.join('|')})`)
  if (!SOURCES.includes(source)) return invalid(`source '${source}' no válida (${SOURCES.join('|')})`)
  for (const [name, [lo, hi]] of Object.entries(RANGOS)) {
    const v = numbers[name]
    if (!Number.isFinite(v) || v < lo || v > hi) return invalid(`${name} debe estar en [${lo}, ${hi}]`)
  }

  const cwd = path.join(process.cwd())
  const args = [
    '-m', 'python.serve',
    '--app', app,
    '--period', period,
    '--mode', mode,
    '--accumulation-rate', String(numbers.accumulation_rate),
    '--real-term', String(numbers.real_term),
    '--source', source,
    '--imb-alpha', String(numbers.imb_alpha),
  ]

  try {
    // Async spawn keeps the event loop free. CANTILLON_PREFER_API=0: the engine reads the embedded
    // dataset directly instead of calling back into this server.
    const { stdout } = await execFileAsync('python3', args, {
      cwd,
      encoding: 'utf-8',
      timeout: 60000,
      maxBuffer: 64 * 1024 * 1024,
      env: { ...process.env, CANTILLON_PREFER_API: '0' },
    })
    return json(JSON.parse(stdout))
  } catch (e) {
    // serve.py always writes one JSON document, also on failure: {"error": {tipo, mensaje, ...}}
    // with exit code 2 (invalid parameters) or 1 (engine error). Never forward raw stdout/stderr (H22).
    let parsed = null
    try { parsed = JSON.parse(e?.stdout || '') } catch { parsed = null }
    if (parsed?.error) return json(parsed, e?.code === 2 ? 400 : 500)
    const tipo = e?.killed ? 'tiempo_agotado' : 'puente_caido'
    console.error('python bridge failed', e?.code, String(e?.stderr || e?.message || e).slice(0, 2000))
    return json({ error: { tipo, mensaje: 'el motor de Python no respondió con un JSON válido' } }, 500)
  }
}

export const dynamic = 'force-dynamic'
