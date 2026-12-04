"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";

import { Button } from "@/components/ui/button";
import { esci } from "@/lib/api";
import { useBiglietto } from "@/lib/sessione";

// La barra in alto, uguale su tutte le pagine (sta nel layout).
export default function Intestazione() {
  const biglietto = useBiglietto(); // c'è il biglietto = sei dentro
  const router = useRouter();

  function gestisciEsci() {
    esci();
    router.push("/");
  }

  return (
    <header className="border-b bg-background">
      <nav className="mx-auto flex max-w-5xl items-center gap-6 px-4 py-3">
        <Link href="/" className="text-lg font-semibold">
          NetReader
        </Link>
        <Link href="/" className="text-sm text-muted-foreground hover:text-foreground">
          Catalogo
        </Link>
        <Link href="/confronta" className="text-sm text-muted-foreground hover:text-foreground">
          Confronta
        </Link>
        <Link href="/analizza" className="text-sm text-muted-foreground hover:text-foreground">
          Analizza la tua rete
        </Link>
        <Link href="/reti-utenti" className="text-sm text-muted-foreground hover:text-foreground">
          Reti degli utenti
        </Link>
        {biglietto && (
          <Link href="/preferiti" className="text-sm text-muted-foreground hover:text-foreground">
            I miei preferiti
          </Link>
        )}
        <div className="ml-auto">
          {biglietto ? (
            <Button variant="outline" size="sm" onClick={gestisciEsci}>
              Esci
            </Button>
          ) : (
            <Link href="/accedi" className="text-sm font-medium hover:underline">
              Accedi
            </Link>
          )}
        </div>
      </nav>
    </header>
  );
}
