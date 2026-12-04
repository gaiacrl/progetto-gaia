"use client";

import { useState } from "react";

import SpiegazioneMetrica from "@/components/SpiegazioneMetrica";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { formatta } from "@/lib/metriche";

// Un blocco di schede: "Struttura" oppure "Dimensione". Lo usano la scheda di una rete e la pagina "Analizza".
// "rete" è un oggetto con i valori delle metriche (le chiavi sono i nomi delle colonne, es. "clustering").
// Ogni scheda è un bottone: cliccandola si apre sotto la spiegazione lunga della metrica.
export default function GruppoMetriche({ titolo, sottotitolo, metriche, rete }) {
  const [aperta, setAperta] = useState(null); // la chiave della metrica aperta, o null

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
          <button
            key={m.chiave}
            type="button"
            onClick={() => setAperta(aperta === m.chiave ? null : m.chiave)}
            aria-expanded={aperta === m.chiave}
            className="group h-full rounded-xl text-left focus-visible:ring-2 focus-visible:ring-ring focus-visible:outline-none"
          >
          <Card
            className={`h-full gap-2 py-4 transition duration-200 group-hover:-translate-y-0.5 group-hover:scale-[1.02] group-hover:border-foreground/20 group-hover:shadow-md ${
              aperta === m.chiave ? "border-foreground/40 shadow-md" : ""
            }`}
          >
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
              <span className="mt-2 block font-medium text-foreground/60 group-hover:text-foreground">
                {aperta === m.chiave ? "Chiudi la spiegazione" : "Leggi la spiegazione →"}
              </span>
            </CardContent>
          </Card>
          </button>
        ))}
      </div>
      {aperta && <SpiegazioneMetrica chiave={aperta} rete={rete} onChiudi={() => setAperta(null)} />}
    </section>
  );
}
