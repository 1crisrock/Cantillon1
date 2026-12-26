import './globals.css'
import { Toaster } from '@/components/ui/sonner'
import { Providers } from '@/app/providers'
import { DashboardProvider } from '@/lib/dashboard-context'
import Navbar from '@/components/Navbar'
import GlobalControls from '@/components/GlobalControls'
import StudyChat from '@/components/StudyChat'

export const metadata = {
  title: 'Cantillon Tracker: estudiar marxismo cuantitativo con datos de la Argentina',
  description: 'Tablero abierto con cuentas del INDEC para aprender qué separa los datos publicados del capital constante, el capital variable y la plusvalía. Incluye fuentes, criterios y límites.',
}

export default function RootLayout({ children }) {
  return (
    <html lang="en" className="dark">
      <body className="antialiased bg-background text-foreground">
        <Providers>
          <DashboardProvider>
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
