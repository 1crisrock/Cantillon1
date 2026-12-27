import test from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { COMUN } from '../../lib/textos/comun.js'
import { TEXTOS_INICIO } from '../../lib/textos/inicio.js'
import { TEXTOS_ABOUT } from '../../lib/textos/about.js'
import { TEXTOS_CUENTAS } from '../../lib/textos/cuentas.js'
import { TEXTOS_RECORRIDO } from '../../lib/textos/recorrido.js'
import { TEXTOS_ESTUDIAR } from '../../lib/textos/estudiar.js'
import { TEXTOS_TUTOR } from '../../lib/textos/tutor.js'
import { instrucciones, TERMINOS_EN } from '../../lib/chat/instrucciones.js'
import { TEXTOS_CUENTA_2023 } from '../../lib/textos/cuenta2023.js'
import { TEXTOS_PARTICIPACION_2024 } from '../../lib/textos/participacion2024.js'
import { TEXTOS_CONTROLES } from '../../lib/textos/controles.js'
import { celda, rotularKpi } from '../../lib/rotular-cuentas.js'
import { numero, porcentaje, trimestre } from '../../lib/formato-numeros.js'
import { execFileSync } from 'node:child_process'
import { IDIOMAS, rutaVista, VISTAS } from '../../lib/vistas.js'

const hojas = (x, ruta = '') => (x && typeof x === 'object'
  ? Object.entries(x).flatMap(([k, v]) => hojas(v, `${ruta}.${k}`)) : [[ruta, x]])

// Iguales a propósito en los dos idiomas.
const IGUALES = [/^\.periodos\./, /^\.desde\.all$/, /^\.estados\.experimental$/, /^\.fuentesLista\.\d+\.1$/, /^\.siglasLista\.\d+\.0$/, /^\.menuExperimental$/,
  // Fórmulas y siglas del INDEC.
  /^\.kpis\.\w+\.tip\.2$/, /^\.kpis\.(rate_of_surplus_value|organic_composition)\.formula$/, /^\.kpis\.conv_ebe_rta\.label$/, /^\.tabla\.tip\.2$/, /^\.estados\.ok$/, /^\.columnas\.0$/, /^\.insignia$/, /^\.filas\.cvs$/, /^\.origenes\.indec$/, /^\.consultas\.columnas\.1$/, /^\.etapas\.2\.lectura\.3$/, /^\.seguir\.3$/, /^\.experimental$/, /^\.temas\.ejercito\.lectura\.0$/]

for (const [nombre, textos] of Object.entries({ COMUN, TEXTOS_INICIO, TEXTOS_ABOUT, TEXTOS_CUENTAS, TEXTOS_CUENTA_2023, TEXTOS_PARTICIPACION_2024, TEXTOS_CONTROLES, TEXTOS_TUTOR, TEXTOS_RECORRIDO, TEXTOS_ESTUDIAR })) {
  test(`idiomas: ${nombre} está completo y traducido`, () => {
    assert.deepEqual(Object.keys(textos), IDIOMAS)
    const [es, en] = [Object.fromEntries(hojas(textos.es)), Object.fromEntries(hojas(textos.en))]
    assert.deepEqual(Object.keys(en), Object.keys(es))
    for (const [k, v] of Object.entries(es)) {
      if (v === null && en[k] === null) continue // etapas sin gráfico, sin motivos o sin cierre
      assert.ok(en[k], `falta en inglés ${k}`)
      assert.ok(v, `falta en español ${k}`)
      if (!IGUALES.some((r) => r.test(k))) assert.notEqual(v, en[k], `sin traducir ${k}`)
      assert.deepEqual(v.match(/\{\w+\}/g), en[k].match(/\{\w+\}/g), `marcadores distintos en ${k}`)
    }
  })
}

test('idiomas: cada pestaña tiene nombre y dirección propios', () => {
  for (const i of IDIOMAS) assert.deepEqual(Object.keys(COMUN[i].vistas).sort(), [...VISTAS].sort())
  assert.equal(rutaVista('inicio', 'es'), '/')
  assert.equal(rutaVista('inicio', 'en'), '/en')
  assert.equal(rutaVista('about', 'en'), '/en?view=about')
})

test('idiomas: en inglés «surplus» no aparece solo (docs/glosario_es_en.md)', () => {
  for (const [k, v] of [COMUN, TEXTOS_INICIO, TEXTOS_ABOUT, TEXTOS_CUENTAS, TEXTOS_CUENTA_2023, TEXTOS_PARTICIPACION_2024, TEXTOS_CONTROLES, TEXTOS_TUTOR, TEXTOS_RECORRIDO, TEXTOS_ESTUDIAR].flatMap((t) => hojas(t.en))) {
    assert.ok(!/(?<!operating )surplus(?! value| population)/i.test(v || ''), `${k}: ${v}`)
  }
})

test('idiomas: no quedan textos fijos en las pantallas traducidas', () => {
  for (const f of ['AboutView', 'InicioView', 'Navbar', 'GlobalControls', 'Dashboard', 'MarxianView', 'MarxianCharts', 'BacktestingView', 'ChequeosMarxista', 'Cuenta2023', 'Participacion2024', 'StudyChat', 'PreguntarTutor', 'Recorrido', 'Estudiar']) {
    const sueltos = readFileSync(`components/${f}.jsx`, 'utf-8').match(/>[^<>{}=()]*[A-Za-zÁ-ú]{4,}[^<>{}=()]*<\//g)
    assert.equal(sueltos, null, f)
  }
})

const motor = (...args) => JSON.parse(execFileSync('python3', ['-m', 'python.serve', '--app', 'b', ...args],
  { env: { ...process.env, CANTILLON_PREFER_API: '0' }, maxBuffer: 1 << 26 })).payload

test('cuentas: todo indicador que emite el motor tiene texto en los dos idiomas, sin marcadores sueltos', () => {
  for (const periodo of ['milei', 'fernandez', 'macri', 'kirchner', 'all']) {
    for (const extra of [[], ['--source', 'fiscal'], ['--source', 'fiscal', '--mode', 'usd', '--real-term', '40'], ['--mode', 'usd']]) {
      const p = motor('--period', periodo, ...extra)
      for (const i of IDIOMAS) {
        for (const k of p.kpis.map((x) => rotularKpi(x, p, i))) {
          const textos = [k.label, k.value, k.unit, k.formula, k.note, k.requires, k.coverageText].filter(Boolean).join(' | ')
          assert.ok(!/undefined|null|NaN|[{}]/.test(textos), `${periodo} ${i} ${k.key}: ${textos}`)
        }
      }
    }
  }
})

test('cuentas: los números no cambian con el idioma, solo el formato', () => {
  const p = motor('--period', 'milei')
  const k = (clave, i) => rotularKpi(p.kpis.find((x) => x.key === clave), p, i)
  assert.deepEqual([k('conv_part_sal', 'es').value, k('conv_part_sal', 'en').value], ['44,89 %', '44.89%'])
  assert.deepEqual([k('conv_rta', 'es').value, k('conv_rta', 'en').value], ['298.783,83', '298,783.83'])
  assert.deepEqual([k('c', 'es').value, k('c', 'en').value], ['No disponible', 'Not available'])
  assert.match(k('eph_desempleo', 'en').note, /2024-Q1 to 2026-Q1 \(9 quarters\)/)
  assert.match(k('eph_eir_flotante', 'es').note, /^Solo 2026-T1/)
  const fila = p.matrix.rows[0]
  assert.deepEqual(p.matrix.columns.map((c) => celda(c, fila, 'es')).slice(-3), ['43,3 %', '41,5 %', '16,1 %'])
  assert.equal(numero(null, 'es'), '—'); assert.equal(porcentaje(undefined, 'en'), '—'); assert.equal(trimestre('2024-T1', 'en'), '2024-Q1')
})

test('tutor: los términos en inglés son los del glosario, y cada error de la API tiene texto', () => {
  const glosario = readFileSync('docs/glosario_es_en.md', 'utf-8')
  for (const [es, en] of Object.entries(TERMINOS_EN)) {
    const fila = glosario.split('\n').find((l) => l.startsWith(`| ${es} |`) || l.startsWith(`| ${es} (`))
    assert.ok(fila?.includes(` ${en} |`), `${es} = ${en}`)
  }
  const tipos = [...readFileSync('app/api/chat/route.js', 'utf-8').matchAll(/fallo\('(\w+)'/g)].map((m) => m[1]).concat('tiempo_agotado', 'modelo')
  for (const t of tipos) assert.ok(TEXTOS_TUTOR.es.errores[t] && TEXTOS_TUTOR.en.errores[t], t)
  assert.ok(instrucciones({ idioma: 'en' }).includes('respondé en inglés, el idioma de la pantalla'))
  assert.ok(instrucciones().includes('respondé en español, el idioma de la pantalla'))
})
