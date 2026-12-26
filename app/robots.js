import { SITIO } from '@/lib/constants/marca'

// /api/ queda afuera: cada pedido lanza un proceso de Python, y los datos ya están escritos en las páginas.
export default function robots() {
  return { rules: { userAgent: '*', allow: '/', disallow: '/api/' }, sitemap: `${SITIO}/sitemap.xml` }
}
