"use client";

import { useSearchParams } from "next/navigation";
import { Suspense, useEffect, useState } from "react";

import Messaggio from "@/components/Messaggio";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { chiedi } from "@/lib/api";
import { formatta, tipoDi } from "@/lib/metriche";

// Next.js vuole che chi legge l'indirizzo (?a=1) stia dentro un <Suspense>.
export default function PaginaConfronta() {
  return (
    <Suspense fallback={<Messaggio>Caricamento…</Messaggio>}>
      <Confronto />
    </Suspense>
  );
}

function Confronto() {
  const parametri = useSearchParams();
  const [reti, setReti] = useState([]);
  const [a, setA] = useState(parametri.get("a") ?? ""); // /confronta?a=1 arriva dalla scheda
  const [b, setB] = useState("");
  const [confronto, setConfronto] = useState(null);
  const [errore, setErrore] = useState("");

  useEffect(() => {
    chiedi("/reti").then(setReti).catch(() => setErrore("Non riesco a contattare il backend: è acceso?"));
  }, []);

  // Quando sono scelte tutte e due: GET /reti/confronta?a=…&b=…
  useEffect(() => {
    if (!a || !b) return;
    let attivo = true;
    chiedi(`/reti/confronta?a=${a}&b=${b}`)
      .then((dati) => {
        if (!attivo) return;
        setConfronto(dati);
        setErrore("");
      })
      .catch((e) => {
        if (!attivo) return;
        setConfronto(null);
        setErrore(e.message); // es. 400 "Scegli due reti diverse"
      });
    return () => {
      attivo = false;
    };
  }, [a, b]);

  return (
    <div className="space-y-6">
      <section>
        <h1 className="text-3xl font-bold tracking-tight">Confronta due reti</h1>
        <p className="mt-2 text-muted-foreground">
          Scegli due reti: vedrai le metriche affiancate e le differenze più evidenti.
        </p>
      </section>

      <section className="grid gap-4 sm:grid-cols-2">
        <SceltaRete etichetta="Rete A" valore={a} cambia={setA} reti={reti} />
        <SceltaRete etichetta="Rete B" valore={b} cambia={setB} reti={reti} />
      </section>

      {errore && <Messaggio tipo="errore">{errore}</Messaggio>}
      {!errore && (!a || !b) && <Messaggio>Scegli due reti per confrontarle.</Messaggio>}

      {confronto && !errore && a && b && (
        <>
          {confronto.frasi.length > 0 && (
            <Card>
              <CardHeader>
                <CardTitle>Le differenze principali</CardTitle>
              </CardHeader>
              <CardContent>
                <ul className="list-disc space-y-2 pl-5">
                  {confronto.frasi.map((frase) => (
                    <li key={frase}>{frase}</li>
                  ))}
                </ul>
              </CardContent>
            </Card>
          )}

          <Card>
            <CardContent className="space-y-5 pt-6">
              <div className="flex justify-between text-sm font-medium">
                <span className="text-sky-700">A · {confronto.a.titolo}</span>
                <span className="text-amber-700">B · {confronto.b.titolo}</span>
              </div>
              {confronto.metriche.map((m) => (
                <RigaMetrica key={m.nome} metrica={m} />
              ))}
            </CardContent>
          </Card>
        </>
      )}
    </div>
  );
}

function SceltaRete({ etichetta, valore, cambia, reti }) {
  return (
    <label className="space-y-1.5 text-sm font-medium">
      <span>{etichetta}</span>
      <select
        value={valore}
        onChange={(e) => cambia(e.target.value)}
        className="block w-full rounded-md border bg-background px-3 py-2"
      >
        <option value="">Scegli una rete…</option>
        {reti.map((r) => (
          <option key={r.id} value={r.id}>
            {r.titolo}
          </option>
        ))}
      </select>
    </label>
  );
}

// Una metrica: il nome al centro, due barre lunghe in proporzione ai valori.
function RigaMetrica({ metrica }) {
  const tipo = tipoDi(metrica.nome); // percentuale, "volte" o numero normale
  const massimo = Math.max(Math.abs(metrica.a ?? 0), Math.abs(metrica.b ?? 0)) || 1;
  const larghezza = (v) => `${(Math.abs(v ?? 0) / massimo) * 100}%`;

  return (
    <div>
      <p className="mb-1 text-center text-sm text-muted-foreground">{metrica.etichetta}</p>
      <div className="grid grid-cols-2 gap-2">
        <div className="flex items-center justify-end gap-2">
          <span className={`text-sm ${metrica.piu_alta === "a" ? "font-semibold" : ""}`}>
            {formatta(metrica.a, tipo)}
          </span>
          <div className="h-3 w-2/3 rounded-l bg-muted">
            <div className="ml-auto h-3 rounded-l bg-sky-500" style={{ width: larghezza(metrica.a) }} />
          </div>
        </div>
        <div className="flex items-center gap-2">
          <div className="h-3 w-2/3 rounded-r bg-muted">
            <div className="h-3 rounded-r bg-amber-500" style={{ width: larghezza(metrica.b) }} />
          </div>
          <span className={`text-sm ${metrica.piu_alta === "b" ? "font-semibold" : ""}`}>
            {formatta(metrica.b, tipo)}
          </span>
        </div>
      </div>
    </div>
  );
}
