import test from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { COMUN } from '../../lib/textos/comun.js'
import { TEXTOS_INICIO } from '../../lib/textos/inicio.js'
import { TEXTOS_ABOUT } from '../../lib/textos/about.js'
import { IDIOMAS, rutaVista, VISTAS } from '../../lib/vistas.js'

const hojas = (x, ruta = '') => (x && typeof x === 'object'
  ? Object.entries(x).flatMap(([k, v]) => hojas(v, `${ruta}.${k}`)) : [[ruta, x]])

// Iguales a propósito en los dos idiomas.
const IGUALES = [/^\.periodos\./, /^\.desde\.all$/, /^\.estados\.experimental$/, /^\.fuentesLista\.\d+\.1$/, /^\.siglasLista\.\d+\.0$/, /^\.experimental$/]
// El recorrido todavía no se tradujo: el aviso existe solo en inglés.
const SOLO_INGLES = ['.recorrido.soloEspanol', '.recorrido.abrir']

for (const [nombre, textos] of Object.entries({ COMUN, TEXTOS_INICIO, TEXTOS_ABOUT })) {
  test(`idiomas: ${nombre} está completo y traducido`, () => {
    assert.deepEqual(Object.keys(textos), IDIOMAS)
    const [es, en] = [Object.fromEntries(hojas(textos.es)), Object.fromEntries(hojas(textos.en))]
    assert.deepEqual(Object.keys(en), Object.keys(es))
    for (const [k, v] of Object.entries(es)) {
      assert.ok(en[k], `falta en inglés ${k}`)
      if (SOLO_INGLES.includes(k)) continue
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
  for (const [k, v] of [COMUN, TEXTOS_INICIO, TEXTOS_ABOUT].flatMap((t) => hojas(t.en))) {
    assert.ok(!/(?<!operating )surplus(?! value)/i.test(v), `${k}: ${v}`)
  }
})

test('idiomas: no quedan textos fijos en las pantallas traducidas', () => {
  for (const f of ['AboutView', 'InicioView', 'Navbar', 'GlobalControls', 'Dashboard']) {
    const sueltos = readFileSync(`components/${f}.jsx`, 'utf-8').match(/>[^<>{}=()]*[A-Za-zÁ-ú]{4,}[^<>{}=()]*<\//g)
    assert.equal(sueltos, null, f)
  }
})
