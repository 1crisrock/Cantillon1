import { NextResponse } from 'next/server'
import { execFile } from 'child_process'
import { promisify } from 'util'

const execFileAsync = promisify(execFile)

// c, v, s y tasa de plusvalía de 2023, experimentales (ficha PUB): python/cuenta/publicacion.py. Sin valores si un control no pasa.
// Los archivos no cambian mientras corre la app: un resultado bueno se guarda en memoria.
let guardado = null

export async function GET() {
  if (guardado) return NextResponse.json(guardado)
  try {
    const { stdout } = await execFileAsync('python3', ['-m', 'python.cuenta.publicacion'], {
      cwd: process.cwd(), encoding: 'utf-8', timeout: 60000, maxBuffer: 1024 * 1024,
    })
    const doc = JSON.parse(stdout)
    if (doc.estado === 'experimental') guardado = doc
    else console.error('cuenta-2023', doc.error)
    return NextResponse.json({ ...doc, error: undefined }, { headers: { 'Cache-Control': 'no-store' } })
  } catch (e) {
    console.error('cuenta-2023', e?.message)
    return NextResponse.json({ estado: 'no_disponible' }, { status: 500 })
  }
}

export const dynamic = 'force-dynamic'
