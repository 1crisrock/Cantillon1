// La pestaña se elige en el servidor a partir de ?view=, para que el texto de Inicio y About llegue en el HTML.
import Dashboard from '@/components/Dashboard'
import { VISTA_INICIAL, VISTAS } from '@/lib/vistas'

export default async function Page({ searchParams }) {
  const { view } = await searchParams
  return <Dashboard vistaInicial={VISTAS.includes(view) ? view : VISTA_INICIAL} />
}
