"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { Suspense, useEffect, useState } from "react";

import BadgeDominio from "@/components/BadgeDominio";
import Messaggio from "@/components/Messaggio";
import StellinaPreferito from "@/components/StellinaPreferito";
import { Badge } from "@/components/ui/badge";
import { buttonVariants } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { chiedi } from "@/lib/api";
import { formatta, METRICHE } from "@/lib/metriche";

// La scheda di una rete: /reti/1, /reti/2... Il numero arriva dall'indirizzo.
// Next.js vuole che chi legge l'indirizzo (useParams) stia dentro un <Suspense>:
// il numero esiste solo quando qualcuno apre la pagina, non durante la build.
export default function PaginaRete() {
  return (
    <Suspense fallback={<Messaggio>Caricamento…</Messaggio>}>
      <SchedaRete />
    </Suspense>
  );
}

function SchedaRete() {
  const { id } = useParams();
  const [rete, setRete] = useState(null);
  const [errore, setErrore] = useState("");

  useEffect(() => {
    let attivo = true;
    chiedi(`/reti/${id}`)
      .then((dati) => {
        if (attivo) setRete(dati);
      })
      .catch((e) => {
        if (!attivo) return;
        setErrore(e.stato === 404 ? "Questa rete non esiste." : "Non riesco a contattare il backend: è acceso?");
      });
    return () => {
      attivo = false;
    };
  }, [id]);

  if (errore) return <Messaggio tipo="errore">{errore}</Messaggio>;
  if (!rete) return <Messaggio>Caricamento…</Messaggio>;

  const importata = rete.stato === "importata";

  return (
    <div className="space-y-6">
      <Link href="/" className="text-sm text-muted-foreground hover:underline">
        ← Torna al catalogo
      </Link>

      <section className="space-y-3">
        <div className="flex flex-wrap items-center gap-2">
          <BadgeDominio dominio={rete.dominio} />
          {rete.tag.map((t) => (
            <Badge key={t.id} variant="outline">
              {t.nome}
            </Badge>
          ))}
        </div>
        <h1 className="text-3xl font-bold tracking-tight">{rete.titolo}</h1>
        <p className="max-w-3xl text-muted-foreground">{rete.descrizione}</p>
        <div className="flex flex-wrap items-center gap-4">
          <StellinaPreferito reteId={rete.id} />
          <Link href={`/confronta?a=${rete.id}`} className={buttonVariants({ variant: "outline", size: "sm" })}>
            Confronta con un’altra rete
          </Link>
        </div>
      </section>

      {!importata ? (
        <Messaggio>Le metriche di questa rete non sono ancora state calcolate.</Messaggio>
      ) : (
        <>
          <Card>
            <CardHeader>
              <CardTitle>Cosa ci dicono questi numeri</CardTitle>
            </CardHeader>
            <CardContent className="space-y-3 leading-relaxed">
              {rete.spiegazione?.split("\n\n").map((frase) => (
                <p key={frase}>{frase}</p>
              ))}
            </CardContent>
          </Card>

          <GruppoMetriche
            titolo="Struttura"
            sottotitolo="Si possono confrontare anche tra reti di dimensioni diverse."
            metriche={METRICHE.filter((m) => m.gruppo === "struttura")}
            rete={rete}
          />
          <GruppoMetriche
            titolo="Dimensione"
            sottotitolo="Dipendono da quanto è grande la rete."
            metriche={METRICHE.filter((m) => m.gruppo === "dimensione")}
            rete={rete}
          />
        </>
      )}

      <p className="text-sm text-muted-foreground">
        Dati:{" "}
        <a href={rete.fonte_url} target="_blank" rel="noreferrer" className="underline">
          Netzschleuder
        </a>
      </p>
    </div>
  );
}

// Un blocco di schede: "Struttura" oppure "Dimensione".
function GruppoMetriche({ titolo, sottotitolo, metriche, rete }) {
  return (
    <section className="space-y-3">
      <div>
        <h2 className="text-xl font-semibold">{titolo}</h2>
        <p className="text-sm text-muted-foreground">{sottotitolo}</p>
      </div>
      {/* 4 schede -> 4 colonne, altrimenti 3: così nessuna resta da sola in fondo */}
      <div
        className={`grid gap-3 sm:grid-cols-2 ${metriche.length === 4 ? "lg:grid-cols-4" : "lg:grid-cols-3"}`}
      >
        {metriche.map((m) => (
          <Card key={m.chiave} className="gap-2 py-4">
            <CardHeader className="px-4">
              <p className="text-sm text-muted-foreground">{m.nome}</p>
              <CardTitle className="text-2xl">{formatta(rete[m.chiave], m.tipo)}</CardTitle>
            </CardHeader>
            <CardContent className="px-4 text-xs text-muted-foreground">
              {m.cosa}
              {m.chiave === "clustering" && rete.clustering > 0 && rete.clustering_casuale > 0 && (
                <span className="mt-1 block font-medium text-foreground">
                  Atteso per caso: {formatta(rete.clustering_casuale)} ·{" "}
                  {formatta(rete.clustering / rete.clustering_casuale, "volte")} il caso
                </span>
              )}
            </CardContent>
          </Card>
        ))}
      </div>
    </section>
  );
}
