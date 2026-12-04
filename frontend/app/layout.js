import { Geist, Geist_Mono } from "next/font/google";

import "./globals.css";

import Intestazione from "@/components/Intestazione";

const geistSans = Geist({
  variable: "--font-geist-sans",
  subsets: ["latin"],
});

const geistMono = Geist_Mono({
  variable: "--font-geist-mono",
  subsets: ["latin"],
});

export const metadata = {
  title: "NetReader · catalogo di reti spiegate",
  description:
    "Un catalogo di reti reali con alcune metriche spiegate: clustering, distanza media, comunità, assortatività e densità.",
};

// Il layout avvolge tutte le pagine: l'intestazione in alto, la pagina in mezzo, il piè di pagina in fondo.
export default function RootLayout({ children }) {
  return (
    <html lang="it" className={`${geistSans.variable} ${geistMono.variable} h-full antialiased`}>
      <body className="min-h-full bg-muted/30">
        <Intestazione />
        <main className="mx-auto max-w-5xl px-4 py-8">{children}</main>
        <footer className="border-t">
          <div className="mx-auto flex max-w-5xl flex-wrap items-center justify-between gap-2 px-4 py-6 text-sm text-muted-foreground">
            <span>NetReader · catalogo di reti spiegate · dati delle reti da Netzschleuder</span>
            <a
              href="https://github.com/gaiacrl/progetto-gaia"
              target="_blank"
              rel="noreferrer"
              className="hover:text-foreground hover:underline"
            >
              Codice su GitHub
            </a>
          </div>
        </footer>
      </body>
    </html>
  );
}
