import test from 'node:test'
import assert from 'node:assert/strict'
import { execFileSync } from 'node:child_process'
import { existsSync, readFileSync } from 'node:fs'
import { codigoValido, crearTope, validarMensajes } from '../../lib/chat/acceso.js'
import { recortarDatos } from '../../lib/chat/datos.js'
import { FICHAS, leerFicha } from '../../lib/chat/fichas.js'
import { conversar } from '../../lib/chat/gemini.js'
import { instrucciones } from '../../lib/chat/instrucciones.js'
import { PENDIENTES, QUE_FALTA } from '../../lib/chat/que_falta.js'
import { textoPlano, tramos } from '../../lib/chat/formato.js'

const motor = (p) => JSON.parse(execFileSync('python3', ['-m', 'python.serve', '--app', 'b', '--period', p],
  { env: { ...process.env, CANTILLON_PREFER_API: '0' }, maxBuffer: 1 << 26 }))

test('código: exige igualdad y acepta tildes', () => {
  assert.equal(codigoValido(encodeURIComponent('añó'), 'añó\n'), true)
  for (const x of [null, '', 'otro', '%E0%A4%A']) assert.equal(codigoValido(x, 'añó'), false)
  assert.equal(codigoValido('x', undefined), false)
})

test('tope: corta al máximo y se renueva con la ventana', () => {
  let t = 0
  const tope = crearTope(2, 100, () => t)
  tope.sumar(); assert.equal(tope.vigente(), true)
  tope.sumar(); assert.equal(tope.vigente(), false)
  t = 100; assert.equal(tope.vigente(), true)
})

test('mensajes: rechaza roles, largos y finales inválidos', () => {
  const p = (texto) => ({ rol: 'persona', texto })
  assert.deepEqual(validarMensajes([p('hola')]).mensajes, [p('hola')])
  for (const m of [null, [], [{ rol: 'system', texto: 'x' }], [p('a'.repeat(2001))], [p('a'), { rol: 'tutor', texto: 'b' }]]) {
    assert.ok(validarMensajes(m).error)
  }
  const largo = Array.from({ length: 31 }, (_, i) => (i % 2 ? { rol: 'tutor', texto: 'r' } : p('q')))
  const { mensajes } = validarMensajes(largo)
  assert.ok(mensajes.length <= 20 && mensajes[0].rol === 'persona')
})

test('datos: las seis categorías marxistas llegan como no disponibles y sin número', () => {
  const d = recortarDatos(motor('milei'))
  assert.equal(d.no_disponible.length, 6)
  for (const x of d.no_disponible) assert.deepEqual(Object.keys(x), ['indicador', 'estado', 'requiere'])
  assert.equal(d.cuenta_convencional.montos_por_trimestre[0].rta, 155288666.44)
})

test('datos: los porcentajes llegan calculados, por trimestre, año y período, y sin proporciones de 0 a 1', () => {
  const d = recortarDatos(motor('milei'))
  const p = d.cuenta_convencional.participaciones_pct
  assert.deepEqual(p.por_trimestre[0], { trimestre: '2024-T1', rta: 43.3, imb: 16.1, ebe: 41.5, oins: -0.9 })
  assert.equal(p.por_anio.find((a) => a.anio === 2024).rta, 43.9) // cociente de sumas; el promedio simple da 43,8
  assert.equal(p.periodo.ebe, 41.8)
  assert.equal(p.periodo.desde, '2024-T1')
  assert.ok(p.por_anio.some((a) => !a.completo))
  assert.ok(!JSON.stringify(d.cuenta_convencional).includes('"participacion_salarial":0'))
})

test('instrucciones: copia los porcentajes y no calcula', () => {
  const t = instrucciones()
  for (const x of ['participaciones_pct', 'ni restas entre porcentajes', 'divide sumas']) assert.ok(t.includes(x), x)
})

test('datos: sin CGI ni EPH dice no disponible, y el proxy del ejército de reserva no pasa', () => {
  const d = recortarDatos(motor('kirchner'))
  assert.equal(d.cuenta_convencional.estado, 'no_disponible')
  assert.equal(d.mercado_de_trabajo.estado, 'no_disponible')
  assert.ok(!JSON.stringify(recortarDatos(motor('macri'))).includes('"value"'))
})

test('fichas: existen, sin enlaces internos, y no se puede leer otro archivo', async () => {
  for (const id of Object.keys(FICHAS)) {
    const f = await leerFicha(id)
    assert.ok(f.texto.includes('aprobada') && !f.texto.includes('claude.ai'), id)
  }
  for (const id of ['../README', 'constructor', undefined]) assert.ok((await leerFicha(id)).error)
})

test('conversación: usa la herramienta y devuelve intacta la firma de Gemini', async () => {
  const pedidos = []
  const parte = { functionCall: { name: 'eco', args: { a: 1 }, id: 'f1' }, thoughtSignature: 'FIRMA' }
  const llamar = async (c) => {
    pedidos.push(structuredClone(c))
    return { candidates: [{ content: { role: 'model', parts: pedidos.length === 1 ? [parte] : [{ text: 'pienso', thought: true }, { text: 'listo' }] } }] }
  }
  const r = await conversar({
    sistema: 's', mensajes: [{ rol: 'persona', texto: 'q' }], llamar,
    herramientas: { eco: { declaracion: { name: 'eco' }, ejecutar: (a) => ({ ok: a.a }) } },
  })
  assert.equal(r.texto, 'listo')
  assert.deepEqual(r.consultas, [{ herramienta: 'eco', args: { a: 1 }, resultado: { ok: 1 } }])
  assert.deepEqual(pedidos[1].contents[1].parts[0], parte)
  assert.deepEqual(pedidos[1].contents[2].parts[0].functionResponse, { id: 'f1', name: 'eco', response: { ok: 1 } })
})

test('conversación: si la herramienta falla lo informa, y no entra en un bucle', async () => {
  let n = 0
  const llamar = async (c) => {
    n += 1
    if (c.toolConfig.functionCallingConfig.mode === 'NONE') return { candidates: [{ content: { parts: [{ text: 'fin' }] } }] }
    return { candidates: [{ content: { parts: [{ functionCall: { name: 'rota' } }] } }] }
  }
  const r = await conversar({
    sistema: '', mensajes: [{ rol: 'persona', texto: 'q' }], llamar,
    herramientas: { rota: { declaracion: {}, ejecutar: () => { throw new Error('secreto') } } },
  })
  assert.equal(n, 5)
  assert.ok(!JSON.stringify(r.consultas).includes('secreto'))
})

test('instrucciones y despliegue: reglas centrales presentes y fichas en la imagen', () => {
  const t = instrucciones({ pantalla: 'marxian', periodo: 'macri' })
  for (const x of ['no disponibles', 'consultar_datos', 'leer_ficha', 'Marxian Accounts', 'macri']) assert.ok(t.includes(x), x)
  assert.ok(readFileSync('Dockerfile', 'utf-8').includes('COPY docs/hito_a/decisiones'))
  assert.ok(readFileSync('.dockerignore', 'utf-8').trim().endsWith('!docs/hito_a/decisiones'))
  assert.ok(existsSync('docs/chat_estudio.md'))
})

test('qué falta: las fichas pendientes coinciden con el índice de decisiones', () => {
  const indice = readFileSync('docs/hito_a/decisiones/README.md', 'utf-8')
  const estados = [...indice.matchAll(/^\| (D\d[ab]?) \| [^|]+ \| ([^|]+) \|/gm)].map((m) => [m[1], m[2].trim()])
  assert.ok(estados.length >= 7)
  assert.deepEqual(estados.filter(([, e]) => !e.startsWith('aprobada')).map(([id]) => id).sort(), PENDIENTES)
  for (const id of PENDIENTES) assert.ok(QUE_FALTA.includes(id), id)
})

test('qué falta: llega a las instrucciones y no trae tasas', () => {
  assert.ok(instrucciones().includes(QUE_FALTA))
  assert.ok(!/\d\s?%/.test(QUE_FALTA))
})

test('formato: negrita y cursiva sin romper multiplicaciones', () => {
  assert.deepEqual(tramos('de *El Capital*, **s / v** y `c`.'), [
    { texto: 'de ', estilo: null }, { texto: 'El Capital', estilo: 'cursiva' }, { texto: ', ', estilo: null },
    { texto: 's / v', estilo: 'negrita' }, { texto: ' y c.', estilo: null },
  ])
  for (const t of ['a * b * c', '2*3*4', 'un * suelto']) assert.deepEqual(tramos(t), [{ texto: t, estilo: null }])
})

test('formato: saca el LaTeX suelto y no toca los montos', () => {
  const plano = (t) => tramos(t).map((x) => x.texto).join('')
  assert.equal(plano('la plusvalía ($s$) y ($s / C$), no $c$.'), 'la plusvalía (s) y (s / C), no c.')
  for (const t of ['entre $155 y $200', 'US$ 5 y US$ 10', '$ 3 billones']) assert.equal(plano(t), t)
})

test('copiar: texto común, con listas y párrafos, sin marcas', () => {
  assert.equal(textoPlano('## Título\n\nEl **EBE** no es *plusvalía* ($s$).\n\n* Uno: `x`\n* **Dos**\n1. Tres\n'),
    'Título\n\nEl EBE no es plusvalía (s).\n\n- Uno: x\n- Dos\n1. Tres')
})

test('datos: la EPH separa el promedio del período de lo que es solo del último trimestre', () => {
  const m = recortarDatos(motor('milei')).mercado_de_trabajo
  assert.ok('Tasa_Desempleo_pct' in m.promedio_del_periodo && !('Desglose_EIR' in m.promedio_del_periodo))
  assert.ok('Desglose_EIR' in m.solo_ultimo_trimestre && 'PEA_poblacion' in m.solo_ultimo_trimestre)
  assert.equal(m.trimestres, m.por_trimestre.length)
})

test('tutor: precisiones que falló en inglés el 26-dic', () => {
  const t = instrucciones({ idioma: 'en' })
  for (const x of ['asalariados registrados y a los no registrados', 'No ofrezcas EBE / RTA por tu cuenta', 'no se lo atribuyas a Shaikh y Tonak']) assert.ok(t.includes(x), x)
})
