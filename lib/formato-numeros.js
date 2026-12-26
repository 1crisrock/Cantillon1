// Números y trimestres según el idioma. Solo formato: no calcula.
export const LOCALE = { es: 'es-AR', en: 'en-US' }
export const numero = (n, idioma, decimales = 2, minimos = decimales) => (n === null || n === undefined || Number.isNaN(Number(n)) ? '—'
  : Number(n).toLocaleString(LOCALE[idioma], { minimumFractionDigits: minimos, maximumFractionDigits: decimales }))
export const porcentaje = (n, idioma, decimales = 1) => {
  const x = numero(n, idioma, decimales)
  return x === '—' ? x : `${x}${idioma === 'es' ? ' %' : '%'}`
}
export const trimestre = (q, idioma) => (idioma === 'es' ? String(q).replace('-Q', '-T') : String(q).replace('-T', '-Q'))
export const rellenar = (texto, valores = {}) => texto.replace(/\{(\w+)\}/g, (m, k) => (k in valores ? valores[k] : m))
