// Separa negrita y cursiva de Markdown en tramos: [{ texto, estilo: 'negrita' | 'cursiva' | null }].
// Sin «lookbehind» en la expresión: los Safari anteriores a 16.4 no lo admiten y la página no cargaría.
const MARCAS = /\*\*[^*]+\*\*|\*[^*\s](?:[^*]*[^*\s])?\*/g
const LETRA = /[\p{L}\p{N}_*]/u

export function tramos(linea) {
  const out = []
  const sumar = (texto, estilo = null) => {
    if (!texto) return
    const limpio = estilo ? texto : texto.replace(/`([^`]+)`/g, '$1')
    if (!estilo && out.length && !out.at(-1).estilo) out.at(-1).texto += limpio
    else out.push({ texto: limpio, estilo })
  }
  let desde = 0
  for (const m of linea.matchAll(MARCAS)) {
    const fin = m.index + m[0].length
    sumar(linea.slice(desde, m.index))
    if (m[0].startsWith('**')) sumar(m[0].slice(2, -2), 'negrita')
    // «2*3*4» es una cuenta, no una cursiva: el asterisco no puede venir pegado a una letra o un número.
    else if (LETRA.test(linea[m.index - 1] || ' ') || LETRA.test(linea[fin] || ' ')) sumar(m[0])
    else sumar(m[0].slice(1, -1), 'cursiva')
    desde = fin
  }
  sumar(linea.slice(desde))
  return out
}
