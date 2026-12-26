// Armazón común de los dos idiomas. Cada idioma tiene su propio layout raíz (app/(es) y app/en) para que
// <html lang> y los metadatos lleguen correctos desde el servidor.
import '@/app/globals.css'
import { Toaster } from '@/components/ui/sonner'
import { Providers } from '@/app/providers'
import { DashboardProvider } from '@/lib/dashboard-context'
import Navbar from '@/components/Navbar'
import GlobalControls from '@/components/GlobalControls'
import StudyChat from '@/components/StudyChat'
import { SIGLA, SITIO } from '@/lib/constants/marca'
import { COMUN } from '@/lib/textos/comun'

export const metadatos = (idioma) => {
  const t = COMUN[idioma]
  const title = `${SIGLA} · ${t.nombre}`
  const images = [{ url: `/marca/compartir-${idioma}.png`, width: 1200, height: 630, alt: title }]
  return {
    metadataBase: new URL(SITIO),
    title,
    description: t.descripcion,
    manifest: `/marca/manifest-${idioma}.json`,
    icons: {
      icon: [{ url: '/favicon.ico', sizes: '48x48' }, { url: '/marca/icono.svg', type: 'image/svg+xml' }],
      apple: '/marca/icono-apple-180.png',
    },
    openGraph: { type: 'website', siteName: SIGLA, locale: t.lang.replace('-', '_'), title, description: t.descripcion, images },
    twitter: { card: 'summary_large_image', title, description: t.descripcion, images },
  }
}

export default function Shell({ idioma, children }) {
  return (
    <html lang={COMUN[idioma].lang} className="dark">
      <body className="antialiased bg-background text-foreground">
        <Providers>
          <DashboardProvider idioma={idioma}>
            <Navbar />
            <GlobalControls />
            {children}
            <StudyChat />
          </DashboardProvider>
        </Providers>
        <Toaster theme="dark" position="bottom-right" />
      </body>
    </html>
  )
}
