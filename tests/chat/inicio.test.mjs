import test from 'node:test'
import assert from 'node:assert/strict'
import { execFileSync } from 'node:child_process'
import { readFileSync } from 'node:fs'
import { COMUN } from '../../lib/textos/comun.js'
import { TEXTOS_ABOUT } from '../../lib/textos/about.js'
import { TEXTOS_RECORRIDO } from '../../lib/textos/recorrido.js'
import { IDIOMAS, rutaVista, VISTA_INICIAL, VISTAS, VISTAS_LEGIBLES } from '../../lib/vistas.js'

test('inicio: los porcentajes coinciden con el motor', () => {
  const d = JSON.parse(readFileSync('lib/constants/inicio.json', 'utf-8'))
  const { payload } = JSON.parse(execFileSync('python3', ['-m', 'python.serve', '--app', 'b', '--period', 'milei'],
    { env: { ...process.env, CANTILLON_PREFER_API: '0' }, maxBuffer: 1 << 26 }))
  const t = payload.raw.convencional.trimestral.find((q) => q.q === d.trimestre)
  for (const [clave, campo] of [['asalariados', 'rta'], ['ingreso_mixto', 'imb'], ['excedente_bruto', 'ebe'], ['otros_impuestos_netos', 'oins']]) {
    assert.equal(d[clave], Math.round((1000 * t[campo]) / t.vab) / 10, clave)
  }
})

test('inicio: las pestañas del menú y los ids del servidor son los mismos', () => {
  const menu = readFileSync('lib/dashboard-context.jsx', 'utf-8').split('DASHBOARD_VIEWS = [')[1].split('\n]')[0]
  assert.deepEqual([...menu.matchAll(/\{ id: '(\w+)'/g)].map((m) => m[1]), VISTAS)
  assert.ok(VISTAS.includes(VISTA_INICIAL))
})

test('nombre: Inicio y About aclaran que no es el INDEC, y no queda el nombre viejo en pantalla', () => {
  assert.ok(readFileSync('components/InicioView.jsx', 'utf-8').includes('{comun.independencia}'))
  for (const i of IDIOMAS) assert.match(COMUN[i].independencia + TEXTOS_ABOUT[i].intro, i === 'es' ? /sin relación con el INDEC.*sin relación con el INDEC/ : /no relation to INDEC.*no relation to INDEC/)
  for (const f of ['components/Shell.jsx', 'components/Pagina.jsx', 'lib/textos/comun.js', 'lib/textos/inicio.js', 'lib/textos/about.js', 'components/Navbar.jsx', 'components/InicioView.jsx', 'components/AboutView.jsx']) {
    assert.ok(!/Cantillon Tracker/.test(readFileSync(f, 'utf-8')), f)
  }
})

test('buscadores: las pestañas legibles existen y las experimentales quedan afuera', () => {
  assert.ok(VISTAS_LEGIBLES.every((v) => VISTAS.includes(v)))
  for (const v of ['cantillon', 'reproduction']) assert.ok(!VISTAS_LEGIBLES.includes(v), v)
  assert.equal(rutaVista('inicio'), '/')
  assert.equal(rutaVista('marxian'), '/?view=marxian')
})

test('recorrido: datos del motor, ejemplos rotulados y ejercicios bien resueltos, en los dos idiomas', () => {
  assert.ok(readFileSync('components/Recorrido.jsx', 'utf-8').includes("import DATOS from '@/lib/constants/inicio.json'"))
  assert.equal((100 * 3) / 5, 60); assert.equal((100 * (9 - 5)) / 5, 80)
  const claves = {
    es: ['números inventados', 'En el criterio de este proyecto, sale de la plusvalía', '3 / 5, o sea 60 %', '4 / 5, o sea 80 %'],
    en: ['invented numbers', 'In this project’s criterion, it comes out of surplus value', '3 / 5, or 60%', '4 / 5, or 80%'],
  }
  for (const i of IDIOMAS) {
    const t = JSON.stringify(TEXTOS_RECORRIDO[i])
    assert.ok(!/4[13][,.][35]/.test(t), 'los porcentajes del INDEC no se escriben a mano')
    for (const x of claves[i]) assert.ok(t.includes(x), x) // el IVA es criterio propio (O2a), no de Shaikh y Tonak
    assert.equal(TEXTOS_RECORRIDO[i].etapas.length, 3)
  }
})
