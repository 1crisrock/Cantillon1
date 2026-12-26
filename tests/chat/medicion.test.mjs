import test from 'node:test'
import assert from 'node:assert/strict'
import { dispositivoDe, origenDe, registrar, visita } from '../../lib/medicion.js'

const PC = 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/140 Safari/537.36'
const CEL = 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605 Mobile/15E148 Safari/604.1'

test('medición: una visita queda en etiquetas de listas cerradas', () => {
  assert.deepEqual(visita({ vista: 'marxian', idioma: 'en', entrada: true, origen: 'www.google.com.ar' }, CEL),
    { evento: 'visita', vista: 'marxian', idioma: 'en', dispositivo: 'celular', entrada: 'si', origen: 'google' })
  assert.equal(visita({ vista: 'about', idioma: 'es', entrada: false, origen: 'www.google.com' }, PC).origen, 'interno')
})

test('medición: nada que mande el navegador llega tal cual al registro', () => {
  const v = visita({ vista: 'inicio', idioma: 'es', entrada: true, origen: 'intranet.sindicato-x.org', ip: '200.1.2.3', nombre: 'Ana' }, PC)
  assert.equal(v.origen, 'otro')
  assert.doesNotMatch(JSON.stringify(v), /200\.1|Ana|sindicato|Mozilla|Linux/)
  const lineas = []; const log = console.log; console.log = (x) => lineas.push(x)
  try { registrar(v) } finally { console.log = log }
  assert.deepEqual(Object.keys(JSON.parse(lineas[0])).sort(), ['dispositivo', 'entrada', 'evento', 'idioma', 'message', 'origen', 'vista'])
})

test('medición: no cuenta robots ni datos inventados', () => {
  for (const a of ['', undefined, 'Googlebot/2.1', 'curl/8', 'facebookexternalhit/1.1', 'WhatsApp/2.23']) assert.equal(visita({ vista: 'inicio', idioma: 'es' }, a), null)
  for (const c of [null, {}, { vista: 'admin', idioma: 'es' }, { vista: 'inicio', idioma: 'fr' }]) assert.equal(visita(c, PC), null)
})

test('medición: orígenes y dispositivos', () => {
  const casos = { '': 'directo', 't.co': 'x', 'l.instagram.com': 'instagram', 'gemini.google.com': 'asistentes', 'chatgpt.com': 'asistentes', 'www.google.com': 'google', 'notgoogle.com': 'otro', 'google.com.evil.io': 'otro' }
  for (const [h, o] of Object.entries(casos)) assert.equal(origenDe(h), o, h)
  assert.equal(dispositivoDe('Mozilla/5.0 (Linux; Android 14; SM-X200) AppleWebKit Safari'), 'tableta')
  assert.equal(dispositivoDe('Mozilla/5.0 (Linux; Android 14; Pixel) AppleWebKit Mobile Safari'), 'celular')
})
