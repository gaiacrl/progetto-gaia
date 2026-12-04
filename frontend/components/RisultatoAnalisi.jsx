"use client";

import { DisegnoDati } from "@/components/DisegnoRete";
import GruppoMetriche from "@/components/GruppoMetriche";
import Messaggio from "@/components/Messaggio";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { formatta, METRICHE } from "@/lib/metriche";

// Il risultato dell'analisi di una rete caricata: spiegazione, hub, disegno e metriche.
// Lo usano la pagina "Analizza" e la pagina di una rete pubblicata da un utente.
export default function RisultatoAnalisi({ analisi, definizioni = {} }) {
  return (
    <>
      {analisi.avvisi.length > 0 && (
        <Messaggio>
          {analisi.avvisi.map((a) => (
            <span key={a} className="block">
              {a}
            </span>
          ))}
        </Messaggio>
      )}

      <Card>
        <CardHeader>
          <CardTitle>Cosa ci dicono questi numeri</CardTitle>
        </CardHeader>
        <CardContent className="space-y-3 leading-relaxed">
          {analisi.spiegazione.split("\n\n").map((frase) => (
            <p key={frase}>{frase}</p>
          ))}
        </CardContent>
      </Card>

      <ElencoHub hub={analisi.hub} definizioni={definizioni} />

      {analisi.disegno && (
        <Card>
          <CardHeader>
            <CardTitle>La rete disegnata</CardTitle>
          </CardHeader>
          <CardContent>
            <DisegnoDati disegno={analisi.disegno} nomi={analisi.nomi} />
          </CardContent>
        </Card>
      )}

      <GruppoMetriche
        titolo="Struttura"
        sottotitolo="Si possono confrontare anche tra reti di dimensioni diverse."
        metriche={METRICHE.filter((m) => m.gruppo === "struttura")}
        rete={analisi.metriche}
      />
      <GruppoMetriche
        titolo="Dimensione"
        sottotitolo="Dipendono da quanto è grande la rete."
        metriche={METRICHE.filter((m) => m.gruppo === "dimensione")}
        rete={analisi.metriche}
      />
    </>
  );
}

// Gli hub: i nodi con più collegamenti, con la definizione se c'è, altrimenti un link a Wikipedia
// L'elenco degli hub: lo usano "Analizza", le reti degli utenti e le reti del catalogo.
// La definizione viene da "definizioni" (scritte da chi ha pubblicato la rete) oppure dall'hub stesso
// (reti del catalogo). Senza definizione, se il nome è vero (h.cerca), c'è il link per cercarlo su Wikipedia.
export function ElencoHub({ hub, definizioni = {} }) {
  if (!hub?.length) return null;
  return (
    <Card>
      <CardHeader>
        <CardTitle>Gli hub</CardTitle>
        <CardDescription>
          I nodi con più collegamenti. «Ponte» (betweenness, da 0 a 1) dice quanto un nodo collega parti diverse
          della rete: quante delle strade più corte tra due nodi passano da lì.
        </CardDescription>
      </CardHeader>
      <CardContent>
        <ol className="space-y-3">
          {hub.map((h, i) => (
            <li key={h.nome} className="rounded-lg border p-3">
              <div className="flex flex-wrap items-baseline gap-x-3 gap-y-1">
                <span className="text-sm text-muted-foreground">{i + 1}.</span>
                <span className="font-medium">{h.nome}</span>
                <span className="text-sm text-muted-foreground">
                  {[h.tipo, h.gruppo].filter(Boolean).join(" · ")}
                  {(h.tipo || h.gruppo) && " · "}
                  {h.grado} collegamenti · ponte {formatta(h.ponte)}
                </span>
              </div>
              {definizioni[h.nome] || h.definizione ? (
                <p className="mt-2 text-sm leading-relaxed">{definizioni[h.nome] || h.definizione}</p>
              ) : (
                h.cerca !== false && (
                <a
                  href={`https://it.wikipedia.org/w/index.php?search=${encodeURIComponent(h.nome)}`}
                  target="_blank"
                  rel="noreferrer"
                  className="mt-2 inline-block text-sm text-muted-foreground underline"
                >
                  Nessuna definizione: cerca su Wikipedia
                </a>
                )
              )}
            </li>
          ))}
        </ol>
      </CardContent>
    </Card>
  );
}
