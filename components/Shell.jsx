// Armazón común de los dos idiomas. Cada idioma tiene su propio layout raíz (app/(es) y app/en) para que
// <html lang> y los metadatos lleguen correctos desde el servidor.
import '@/app/globals.css'
import { Toaster } from '@/components/ui/sonner'
import { Providers } from '@/app/providers'
import { DashboardProvider } from '@/lib/dashboard-context'
import Navbar from '@/components/Navbar'
import GlobalControls from '@/components/GlobalControls'
import StudyChat from '@/components/StudyChat'
import { SIGLA } from '@/lib/constants/marca'
import { COMUN } from '@/lib/textos/comun'

export const metadatos = (idioma) => {
  const t = COMUN[idioma]
  return { title: `${SIGLA} · ${t.nombre}`, description: t.descripcion }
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
