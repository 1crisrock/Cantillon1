import test from 'node:test'
import assert from 'node:assert/strict'
import { execFileSync } from 'node:child_process'
import { readFileSync } from 'node:fs'
import { rutaVista, VISTA_INICIAL, VISTAS, VISTAS_LEGIBLES } from '../../lib/vistas.js'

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
  assert.ok(readFileSync('components/InicioView.jsx', 'utf-8').includes('{INDEPENDENCIA}'))
  assert.ok(readFileSync('components/AboutView.jsx', 'utf-8').includes('no relation to INDEC'))
  for (const f of ['app/layout.js', 'app/page.js', 'components/Navbar.jsx', 'components/InicioView.jsx', 'components/AboutView.jsx']) {
    assert.ok(!/Cantillon Tracker/.test(readFileSync(f, 'utf-8')), f)
  }
})

test('buscadores: las pestañas legibles existen y las experimentales quedan afuera', () => {
  assert.ok(VISTAS_LEGIBLES.every((v) => VISTAS.includes(v)))
  for (const v of ['cantillon', 'reproduction']) assert.ok(!VISTAS_LEGIBLES.includes(v), v)
  assert.equal(rutaVista('inicio'), '/')
  assert.equal(rutaVista('marxian'), '/?view=marxian')
})
