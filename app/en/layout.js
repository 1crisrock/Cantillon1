import Shell, { metadatos } from '@/components/Shell'

export const metadata = metadatos('en')

export default function Layout({ children }) {
  return <Shell idioma="en">{children}</Shell>
}
