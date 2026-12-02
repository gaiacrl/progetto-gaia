"use client";

import Link from "next/link";
import { useEffect, useState } from "react";

import { Button } from "@/components/ui/button";
import { chiedi } from "@/lib/api";
import { useBiglietto } from "@/lib/sessione";

// Il bottone ☆ / ★ nella scheda di una rete.
// Senza login invita ad accedere; con il login salva o toglie il preferito.
export default function StellinaPreferito({ reteId }) {
  const biglietto = useBiglietto();
  const [salvata, setSalvata] = useState(false);
  const [errore, setErrore] = useState("");

  // All'apertura: questa rete è già tra i miei preferiti?
  useEffect(() => {
    if (!biglietto) return;
    let attivo = true; // se cambio pagina prima della risposta, la ignoro
    chiedi("/preferiti")
      .then((preferiti) => {
        if (attivo) setSalvata(preferiti.some((p) => p.rete.id === reteId));
      })
      .catch(() => {});
    return () => {
      attivo = false;
    };
  }, [biglietto, reteId]);

  async function cambia() {
    setErrore("");
    try {
      if (salvata) {
        await chiedi(`/reti/${reteId}/preferito`, { method: "DELETE" });
        setSalvata(false);
      } else {
        await chiedi(`/reti/${reteId}/preferito`, { method: "POST" });
        setSalvata(true);
      }
    } catch (e) {
      setErrore(e.message);
    }
  }

  if (!biglietto) {
    return (
      <Link href="/accedi" className="text-sm text-muted-foreground hover:underline">
        ☆ Accedi per salvarla nei preferiti
      </Link>
    );
  }

  return (
    <div className="flex items-center gap-3">
      <Button variant={salvata ? "default" : "outline"} size="sm" onClick={cambia}>
        {salvata ? "★ Nei preferiti" : "☆ Salva nei preferiti"}
      </Button>
      {errore && <span className="text-sm text-red-700">{errore}</span>}
    </div>
  );
}
