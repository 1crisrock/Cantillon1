import { registrar, visita } from '@/lib/medicion'

// Recibe el aviso de que se abrió una pestaña. No guarda nada propio: ver lib/medicion.js.
const vacio = () => new Response(null, { status: 204, headers: { 'Cache-Control': 'no-store' } })

export async function POST(request) {
  const sitio = request.headers.get('sec-fetch-site')
  if (sitio && sitio !== 'same-origin') return vacio()
  try {
    const texto = await request.text()
    const v = texto.length <= 500 ? visita(JSON.parse(texto), request.headers.get('user-agent')) : null
    if (v) registrar(v)
  } catch { /* un aviso mal formado no se cuenta */ }
  return vacio()
}

export const dynamic = 'force-dynamic'
