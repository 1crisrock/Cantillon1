import { NextResponse } from 'next/server'
import { execFile } from 'child_process'
import { promisify } from 'util'

const execFileAsync = promisify(execFile)

// Validaciones de la cuenta 2023 para la pantalla Chequeos: python/cuenta/chequeos.py. Informa si pasan; no trae montos.
// Los archivos no cambian mientras corre la app: un resultado sin error se guarda en memoria.
let guardado = null

export async function GET() {
  if (guardado) return NextResponse.json(guardado)
  try {
    const { stdout } = await execFileAsync('python3', ['-m', 'python.cuenta.chequeos'], {
      cwd: process.cwd(), encoding: 'utf-8', timeout: 60000, maxBuffer: 1024 * 1024,
    })
    const doc = JSON.parse(stdout)
    if (doc.estado !== 'error') guardado = doc
    return NextResponse.json(doc, { headers: { 'Cache-Control': 'no-store' } })
  } catch (e) {
    console.error('chequeos', e?.message)
    return NextResponse.json({ estado: 'error', error: 'chequeos', controles: [], pendientes: [] }, { status: 500 })
  }
}

export const dynamic = 'force-dynamic'
