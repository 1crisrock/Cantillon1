// Solo servidor: datos de Marxian Accounts con los controles por defecto, para que la tabla llegue escrita en el HTML
// (buscadores, asistentes y uso sin JavaScript). Acá no se calcula nada: lo hace python.serve.
// Se guarda en memoria porque lee archivos congelados: solo cambian con un deploy.

import { execFile } from 'child_process'
import { promisify } from 'util'
import PUENTE from '../python/puente_contrato.json'

const ejecutar = promisify(execFile)
const D = PUENTE.defaults
let guardado = null

async function leer() {
  const { stdout } = await ejecutar('python3', ['-m', 'python.serve', '--app', 'b', '--period', D.period,
    '--mode', D.mode, '--source', D.source, '--real-term', String(D.real_term)], {
    cwd: process.cwd(),
    encoding: 'utf-8',
    timeout: 20000,
    maxBuffer: 64 * 1024 * 1024,
    env: { ...process.env, CANTILLON_PREFER_API: '0' },
  })
  return JSON.parse(stdout)
}

// Si el motor falla devuelve null y no lo recuerda: la pestaña pide los datos desde el navegador y muestra el error.
export async function cuentasIniciales() {
  guardado ??= leer()
  try {
    return await guardado
  } catch (e) {
    guardado = null
    console.error('cuentas iniciales', String(e?.stderr || e?.message || e).slice(0, 1000))
    return null
  }
}
