import { SITIO } from '@/lib/constants/marca'
import { IDIOMAS, rutaVista, VISTAS_LEGIBLES } from '@/lib/vistas'

// Solo las pestañas cuyo contenido llega escrito en el HTML. Las experimentales no se ofrecen a los buscadores.
export default function sitemap() {
  return IDIOMAS.flatMap((i) => VISTAS_LEGIBLES.map((v) => ({ url: `${SITIO}${rutaVista(v, i)}` })))
}
