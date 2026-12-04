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

// Il layout avvolge tutte le pagine: l'intestazione in alto, la pagina sotto.
export default function RootLayout({ children }) {
  return (
    <html lang="it" className={`${geistSans.variable} ${geistMono.variable} h-full antialiased`}>
      <body className="min-h-full bg-muted/30">
        <Intestazione />
        <main className="mx-auto max-w-5xl px-4 py-8">{children}</main>
      </body>
    </html>
  );
}
