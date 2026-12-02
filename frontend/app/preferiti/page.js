"use client";

import Link from "next/link";
import { useEffect, useState } from "react";

import CardRete from "@/components/CardRete";
import Messaggio from "@/components/Messaggio";
import { Button } from "@/components/ui/button";
import { chiedi } from "@/lib/api";
import { useBiglietto } from "@/lib/sessione";

// I miei preferiti: GET /preferiti, con il biglietto. Ognuno vede solo i suoi.
export default function Preferiti() {
  const biglietto = useBiglietto();
  const [preferiti, setPreferiti] = useState(null); // null = non ancora arrivati
  const [errore, setErrore] = useState("");

  useEffect(() => {
    if (!biglietto) return;
    let attivo = true;
    chiedi("/preferiti")
      .then((dati) => {
        if (attivo) setPreferiti(dati);
      })
      .catch((e) => {
        if (attivo) setErrore(e.message);
      });
    return () => {
      attivo = false;
    };
  }, [biglietto]);

  async function togli(reteId) {
    try {
      await chiedi(`/reti/${reteId}/preferito`, { method: "DELETE" });
      setPreferiti(preferiti.filter((p) => p.rete.id !== reteId)); // via dalla lista, senza ricaricare
    } catch (e) {
      setErrore(e.message);
    }
  }

  if (!biglietto) {
    return (
      <Messaggio>
        Per vedere i tuoi preferiti{" "}
        <Link href="/accedi" className="font-medium underline">
          accedi
        </Link>
        .
      </Messaggio>
    );
  }

  return (
    <div className="space-y-6">
      <h1 className="text-3xl font-bold tracking-tight">I miei preferiti</h1>
      {errore ? (
        <Messaggio tipo="errore">{errore}</Messaggio>
      ) : preferiti === null ? (
        <Messaggio>Caricamento…</Messaggio>
      ) : preferiti.length === 0 ? (
        <Messaggio>
          Nessun preferito ancora:{" "}
          <Link href="/" className="font-medium underline">
            esplora il catalogo
          </Link>{" "}
          e salva le reti che ti interessano.
        </Messaggio>
      ) : (
        <section className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {preferiti.map((p) => (
            <CardRete
              key={p.rete.id}
              rete={p.rete}
              azione={
                <Button variant="ghost" size="sm" onClick={() => togli(p.rete.id)}>
                  Togli
                </Button>
              }
            />
          ))}
        </section>
      )}
    </div>
  );
}
