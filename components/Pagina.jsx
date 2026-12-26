// La pestaña se elige en el servidor a partir de ?view=, para que su contenido llegue en el HTML.
import Dashboard from '@/components/Dashboard'
import { SITIO } from '@/lib/constants/marca'
import { cuentasIniciales } from '@/lib/motor'
import { IDIOMAS, rutaVista, VISTA_INICIAL, VISTAS } from '@/lib/vistas'

export default async function Pagina({ idioma, searchParams }) {
  const { view } = await searchParams
  const vista = VISTAS.includes(view) ? view : VISTA_INICIAL
  const cuentas = vista === 'marxian' ? await cuentasIniciales() : null
  return (
    <>
      {/* Dirección principal de cada pestaña y su versión en el otro idioma: la app responde también en web.app y
          run.app. React los sube al <head>. No van en metadata.alternates: Next descarta el ?view= si la ruta es «/». */}
      <link rel="canonical" href={`${SITIO}${rutaVista(vista, idioma)}`} />
      {IDIOMAS.map((i) => <link key={i} rel="alternate" hrefLang={i} href={`${SITIO}${rutaVista(vista, i)}`} />)}
      <Dashboard vistaInicial={vista} cuentas={cuentas} />
    </>
  )
}
