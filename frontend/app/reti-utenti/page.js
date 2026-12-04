"use client";

import Link from "next/link";
import { useEffect, useState } from "react";

import Messaggio from "@/components/Messaggio";
import { buttonVariants } from "@/components/ui/button";
import { Card, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { chiedi } from "@/lib/api";
import { formatta, nomeTipo, TIPI_RETE } from "@/lib/metriche";

// /reti-utenti: le reti analizzate e pubblicate da chi usa il sito
export default function RetiUtenti() {
  const [reti, setReti] = useState(null);
  const [errore, setErrore] = useState("");
  const [tipo, setTipo] = useState(null); // null = tutti i tipi

  useEffect(() => {
    let attivo = true;
    chiedi(tipo ? `/reti-utenti?tipo=${tipo}` : "/reti-utenti")
      .then((dati) => attivo && setReti(dati))
      .catch(() => attivo && setErrore("Non riesco a contattare il backend: è acceso?"));
    return () => {
      attivo = false;
    };
  }, [tipo]);

  return (
    <div className="space-y-6">
      <section className="space-y-2">
        <h1 className="text-3xl font-bold tracking-tight">Reti degli utenti</h1>
        <p className="max-w-3xl text-muted-foreground">
          Reti analizzate e pubblicate da chi usa NetReader: argomenti di un esame, amicizie, qualsiasi cosa si
          possa scrivere come elenco di collegamenti.
        </p>
        <Link href="/analizza" className={buttonVariants({ variant: "outline", size: "sm" })}>
          Analizza e pubblica la tua rete
        </Link>
      </section>

      <div className="flex flex-wrap gap-2">
        {[{ valore: null, nome: "Tutti i tipi" }, ...TIPI_RETE].map((t) => (
          <button
            key={t.nome}
            type="button"
            onClick={() => setTipo(t.valore)}
            className={`rounded-md border px-3 py-1.5 text-sm ${
              tipo === t.valore ? "bg-foreground text-background" : "bg-background hover:bg-muted"
            }`}
          >
            {t.nome}
          </button>
        ))}
      </div>

      {errore && <Messaggio tipo="errore">{errore}</Messaggio>}
      {!reti && !errore && <Messaggio>Caricamento…</Messaggio>}
      {reti?.length === 0 && (
        <Messaggio>
          {tipo ? "Nessuna rete di questo tipo, per ora." : "Ancora nessuna rete pubblicata: la prima può essere la tua."}
        </Messaggio>
      )}

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {reti?.map((r) => (
          <Card
            key={r.id}
            className="relative transition duration-200 hover:-translate-y-1 hover:scale-[1.02] hover:border-foreground/20 hover:shadow-md"
          >
            <CardHeader>
              <CardTitle>
                <Link href={`/reti-utenti/${r.id}`} className="after:absolute after:inset-0">
                  {r.titolo}
                </Link>
              </CardTitle>
              <p className="text-xs font-medium text-muted-foreground">{nomeTipo(r.tipo)}</p>
              <CardDescription>
                di {r.autore} · {formatta(r.n_nodi)} nodi · {formatta(r.n_archi)} collegamenti ·{" "}
                {new Date(r.pubblicata_il).toLocaleDateString("it-IT")}
              </CardDescription>
              {r.descrizione && <p className="line-clamp-3 text-sm text-muted-foreground">{r.descrizione}</p>}
            </CardHeader>
          </Card>
        ))}
      </div>
    </div>
  );
}
