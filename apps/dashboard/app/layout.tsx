import type { Metadata } from 'next'
import './globals.css'

export const metadata: Metadata = {
  title: 'ToonNova AI Studio',
  description: 'Automated AI-powered animation production system for YouTube',
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="en" className="dark">
      <body className="bg-brand-darker text-white">
        {children}
      </body>
    </html>
  )
}
