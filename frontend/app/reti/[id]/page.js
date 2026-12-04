"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { Suspense, useEffect, useState } from "react";

import BadgeDominio from "@/components/BadgeDominio";
import DisegnoRete from "@/components/DisegnoRete";
import GruppoMetriche from "@/components/GruppoMetriche";
import { ElencoHub } from "@/components/RisultatoAnalisi";
import Messaggio from "@/components/Messaggio";
import StellinaPreferito from "@/components/StellinaPreferito";
import TrattiTipici from "@/components/TrattiTipici";
import { Badge } from "@/components/ui/badge";
import { buttonVariants } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { chiedi } from "@/lib/api";
import { METRICHE } from "@/lib/metriche";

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
        {(rete.cosa_nodi || rete.cosa_collegamenti) && (
          <dl className="grid max-w-3xl gap-3 sm:grid-cols-2">
            {rete.cosa_nodi && (
              <div className="rounded-lg border p-3">
                <dt className="text-sm font-medium">I nodi sono</dt>
                <dd className="text-sm text-muted-foreground">{rete.cosa_nodi}</dd>
              </div>
            )}
            {rete.cosa_collegamenti && (
              <div className="rounded-lg border p-3">
                <dt className="text-sm font-medium">Un collegamento vuol dire</dt>
                <dd className="text-sm text-muted-foreground">{rete.cosa_collegamenti}</dd>
              </div>
            )}
          </dl>
        )}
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
          {rete.storia && <StoriaRete storia={rete.storia} fonti={rete.storia_fonti} />}

          <DisegnoRete reteId={rete.id} />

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

          <TrattiTipici dominio={rete.dominio.nome} rete={rete} />

          <ElencoHub hub={rete.hub} />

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

// Da dove vengono i dati e cosa hanno scoperto gli studi originali, con le fonti
function StoriaRete({ storia, fonti }) {
  return (
    <Card>
      <CardHeader>
        <CardTitle>La storia di questa rete</CardTitle>
      </CardHeader>
      <CardContent className="space-y-3 leading-relaxed">
        {storia.split("\n\n").map((paragrafo) => (
          <p key={paragrafo}>{paragrafo}</p>
        ))}
        {fonti && (
          <div className="border-t pt-3">
            <p className="text-sm font-medium">Fonti</p>
            <ul className="mt-1 list-disc space-y-1 pl-5 text-sm text-muted-foreground">
              {fonti.split("\n").map((fonte) => (
                <li key={fonte}>{fonte}</li>
              ))}
            </ul>
          </div>
        )}
      </CardContent>
    </Card>
  );
}
