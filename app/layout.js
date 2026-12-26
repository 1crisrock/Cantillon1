import './globals.css'
import { Toaster } from '@/components/ui/sonner'
import { Providers } from '@/app/providers'
import { DashboardProvider } from '@/lib/dashboard-context'
import Navbar from '@/components/Navbar'
import GlobalControls from '@/components/GlobalControls'
import StudyChat from '@/components/StudyChat'
import { BAJADA, INDEPENDENCIA, NOMBRE, SIGLA } from '@/lib/constants/marca'

export const metadata = {
  title: `${SIGLA} · ${NOMBRE}`,
  description: `${BAJADA}. Tablero abierto para aprender qué separa las cuentas publicadas del capital constante, el capital variable y la plusvalía. ${INDEPENDENCIA}`,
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
