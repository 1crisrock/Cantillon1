import Shell, { metadatos } from '@/components/Shell'

export const metadata = metadatos('es')

export default function Layout({ children }) {
  return <Shell idioma="es">{children}</Shell>
}
