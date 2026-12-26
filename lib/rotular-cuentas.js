// Une los números de App B con los textos del idioma. No calcula: elige, nombra y da formato.
import { numero, porcentaje, rellenar, trimestre } from './formato-numeros.js'
import { TEXTOS_CUENTAS } from './textos/cuentas.js'

const DEL_PROMEDIO = ['eph_desempleo', 'eph_informalidad', 'eph_precarizacion', 'eph_eir_pea']
const DEL_ULTIMO = ['eph_eir_flotante', 'eph_eir_latente', 'eph_eir_estancado', 'reserve_army']

export function unidad(u, idioma) {
  const t = TEXTOS_CUENTAS[idioma].unidades
  if (!u || u === '%') return u || ''
  if (u === 'x') return ''
  if (u === 'idx') return t.indice
  if (u.startsWith('B ARS')) return t.mm_pesos
  if (u.startsWith('T ARS')) return t.b_pesos_2024
  const usd = u.match(/^B USD(?: \(RT (\d+)%\))?$/)
  if (usd) return usd[1] ? `${t.mm_usd} (${rellenar(t.ajuste, { x: usd[1] })})` : t.mm_usd
  throw new Error(`unidad sin texto: ${u}`)
}

export const tip = (x) => (x ? { title: x[0], body: x[1], formula: x[2] } : null)

export function rotularKpi(k, payload, idioma) {
  const t = TEXTOS_CUENTAS[idioma]
  const fiscal = payload.raw?.source_mode === 'fiscal'
  const conEph = (payload.reserveArmy || []).filter((r) => r.eph_raw).map((r) => trimestre(r.q, idioma))
  const clave = ['c', 'v', 's'].includes(k.key) && fiscal ? `${k.key}_fiscal`
    : k.key === 'reserve_army' && !conEph.length ? 'reserve_army_proxy' : k.key
  const texto = t.kpis[clave]
  if (!texto) throw new Error(`indicador sin texto: ${clave}`)
  const eph = { desde: conEph[0], hasta: conEph.at(-1), n: conEph.length }
  const p = t.plantillas
  let nota = null
  if (k.key === 'conv_rta' || k.key === 'conv_imb') {
    nota = rellenar(k.coverage ? p.promedioParcial : p.promedio, { n: payload.raw.convencional.trimestres })
  } else if (conEph.length && DEL_PROMEDIO.includes(k.key)) nota = rellenar(p.ephPromedio, eph)
  else if (conEph.length && DEL_ULTIMO.includes(k.key)) nota = rellenar(p.ephUltimo, eph)
  else if (k.key === 'eph_status') nota = rellenar(p.ephCantidad, eph)

  const falta = k.value === null || k.value === undefined || k.status === 'no_disponible'
  return {
    ...k,
    label: rellenar(texto.label, { alfa: numero(payload.raw?.convencional?.alpha, idioma, 2, 0) }),
    value: k.key === 'eph_status' ? t.disponible : falta ? t.noDisponible
      : k.unit === '%' ? porcentaje(k.value, idioma, 2) : numero(k.value, idioma, 2, 0),
    unit: falta || k.unit === '%' ? '' : unidad(k.unit, idioma),
    formula: falta && texto.sinDato ? texto.sinDato : texto.formula || null,
    note: nota,
    requires: k.status === 'no_disponible' ? rellenar(t.requiere, { x: texto.requiere }) : null,
    coverageText: k.coverage ? rellenar(t.cobertura, { x: k.coverage.trimestres_cgi, y: k.coverage.trimestres_periodo }) : null,
    statusText: k.status ? t.estados[k.status] : null,
    muted: falta,
    tip: tip(texto.tip),
  }
}

export function celda(columna, fila, idioma) {
  const v = fila[columna.key]
  if (columna.key === 'q') return trimestre(v, idioma)
  if (columna.pct) return porcentaje(v === null || v === undefined ? v : v * 100, idioma)
  if (columna.en_pct) return porcentaje(v, idioma)
  return numero(v, idioma)
}
