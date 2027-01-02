import test from 'node:test'
import assert from 'node:assert/strict'
import { execFileSync } from 'node:child_process'
import { existsSync, readFileSync } from 'node:fs'
import { COMUN } from '../../lib/textos/comun.js'
import { TEXTOS_ABOUT } from '../../lib/textos/about.js'
import { ANCLAS } from '../../lib/anclas.js'
import { TEXTOS_ESTUDIAR } from '../../lib/textos/estudiar.js'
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

test('podés estudiar: datos del motor, cuentas bien hechas, sin cifras de 2023 y con enlaces que existen', () => {
  const d = JSON.parse(readFileSync('lib/constants/estudiar.json', 'utf-8'))
  const motor = (...args) => JSON.parse(execFileSync('python3', ['-m', 'python.serve', ...args],
    { env: { ...process.env, CANTILLON_PREFER_API: '0' }, maxBuffer: 1 << 26 })).payload
  const b = motor('--app', 'b', '--period', 'milei')
  for (const [q, x] of [d.reparto.antes, d.reparto.despues]) assert.equal(x, b.participaciones.por_trimestre.find((f) => f.trimestre === q).rta, q)
  assert.deepEqual([d.reparto.antes[0], d.reparto.despues[0]], ['2025-T2', '2026-T2']) // los nombra el ejercicio
  assert.ok(d.reparto.despues[1] < d.reparto.antes[1], 'la respuesta dice que bajó')
  const p = motor('--app', 'cuenta').participacion
  assert.equal(p.periodo, '2024-T1')
  assert.deepEqual([d.ajustada.salarial, d.ajustada.ajustada], [p.participacion_salarial_pct, p.participacion_ajustada_pct])
  assert.equal(d.ajustada.mixto, b.participaciones.por_trimestre.find((f) => f.trimestre === '2024-T1').imb)
  assert.equal(d.ajustada.puntos, Math.round(p.participacion_ajustada_pct - p.participacion_salarial_pct))

  // Ejercicios con números inventados.
  assert.deepEqual([40 * 1.05, (100 * 60) / 20, (100 * 60) / 400, 240 - 100, 240 - 60, (100 * 180) / 60, (100 * 30) / 300, (100 * 30) / 150],
    [42, 300, 15, 140, 180, 300, 10, 20])
  for (const i of IDIOMAS) {
    const { temas } = TEXTOS_ESTUDIAR[i]
    assert.equal(Object.keys(temas).length, 8) // siete temas y el caso de las apps de reparto
    for (const id of ['ejercito', 'cvs', 'metodos', 'ganancia', 'plataformas']) assert.match(temas[id].ejercicio, i === 'es' ? /^Con números inventados/ : /^With invented numbers/, id)
    // Las cifras del INDEC no se escriben a mano, y las experimentales van solo en su sección.
    for (const id of Object.keys(temas)) assert.ok(!/\d[,.]\d/.test(JSON.stringify(temas[id])), id)
  }

  const vista = readFileSync('components/Estudiar.jsx', 'utf-8')
  const secciones = ['MarxianView', 'Participacion2024', 'Cuenta2023'].map((f) => readFileSync(`components/${f}.jsx`, 'utf-8')).join('')
  for (const k of Object.keys(ANCLAS)) {
    assert.ok(vista.includes(`ANCLAS.${k}`), k)
    assert.ok(secciones.includes(`id={ANCLAS.${k}}`), k)
  }
  const fichas = [...vista.matchAll(/\$\{FICHAS\}([\w.]+)/g)].map((m) => m[1])
  assert.equal(fichas.length, 6)
  for (const f of fichas) assert.ok(existsSync(`docs/hito_a/decisiones/${f}`), f)
})

test('caso de las apps: cifras con fuente, textos para cada fila y avisos de qué no son', () => {
  const d = JSON.parse(readFileSync('lib/constants/plataformas.json', 'utf-8'))
  const { filas } = d.pedidosya
  // Copiadas del balance de Delivery Hero SE, págs. 26 y 30. Si cambian, se vuelve a mirar el PDF.
  assert.deepEqual(filas.map((f) => [f.id, f.resultado]), [['app', 6], ['reparto', 0.54], ['finanzas', 7.1], ['cocinas', 0], ['otra', -1.09]])
  const r = d.rappi_colombia
  assert.equal(r.ganancia_cada_100, Math.round((100 * r.ganancia_neta) / r.ingresos))
  assert.deepEqual([(100 * 50) / 50, 100 - 40, (100 * 60) / 40], [100, 60, 150]) // ejercicio; cuentapropistas según D1b (A)
  for (const x of [d.pedidosya, r]) assert.match(x.fuente, /^https:/)
  for (const i of IDIOMAS) {
    const t = TEXTOS_ESTUDIAR[i].temas.plataformas
    assert.deepEqual(Object.keys(t.tabla.filas), filas.map((f) => f.id))
    assert.match(t.descripcion, i === 'es' ? /no son del INDEC/ : /not INDEC figures/)
    assert.match(t.leer, i === 'es' ? /no es plusvalía ni tasa de ganancia/ : /neither surplus value nor a rate of profit/)
    assert.match(t.mirar, i === 'es' ? /no disponible/ : /not available/)
  }
})
