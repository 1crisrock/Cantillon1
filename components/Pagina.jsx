// La pestaña se elige en el servidor a partir de ?view=, para que Inicio, Marxian Accounts y About lleguen en el HTML.
import Dashboard from '@/components/Dashboard'
import { SITIO } from '@/lib/constants/marca'
import { cuentasIniciales } from '@/lib/motor'
import { rutaVista, VISTA_INICIAL, VISTAS } from '@/lib/vistas'

const elegir = (view) => (VISTAS.includes(view) ? view : VISTA_INICIAL)

export default async function Page({ searchParams }) {
  const vista = elegir((await searchParams).view)
  const cuentas = vista === 'marxian' ? await cuentasIniciales() : null
  return (
    <>
      {/* Dirección principal de cada pestaña: la app responde también en web.app y run.app. React la sube al <head>.
          No va en metadata.alternates: Next descarta el ?view= cuando la ruta es «/». */}
      <link rel="canonical" href={`${SITIO}${rutaVista(vista)}`} />
      <Dashboard vistaInicial={vista} cuentas={cuentas} />
    </>
  )
}
