// Separa negrita y cursiva de Markdown en tramos: [{ texto, estilo: 'negrita' | 'cursiva' | null }].
// Sin «lookbehind» en la expresión: los Safari anteriores a 16.4 no lo admiten y la página no cargaría.
const MARCAS = /\*\*[^*]+\*\*|\*[^*\s](?:[^*]*[^*\s])?\*/g
const LETRA = /[\p{L}\p{N}_*]/u

// El modelo a veces escribe «$s$» o «$s / C$» aunque se le pide que no use LaTeX: se muestran sin los signos.
// Solo si empieza con una letra pegada al signo, para no tocar montos como «$155 y $200» o «US$ 5».
const sinLatex = (t) => t.replace(/(^|[^\p{L}\p{N}$])\$([A-Za-z][^$\n]{0,40}?)\$(?![\p{L}\p{N}$])/gu, '$1$2')

export function tramos(entrada) {
  const linea = sinLatex(entrada)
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

// La respuesta como texto común, para copiarla: igual que se lee en el panel, sin las marcas de Markdown.
export function textoPlano(texto) {
  return texto.split('\n').map((linea) => {
    const [, sangria, vineta, resto] = linea.match(/^(\s*)([-*•]\s+)?(.*)$/)
    const limpio = tramos(resto.replace(/^#+\s*/, '')).map((t) => t.texto).join('')
    return `${sangria}${vineta ? '- ' : ''}${limpio}`.trimEnd()
  }).join('\n').trim()
}
