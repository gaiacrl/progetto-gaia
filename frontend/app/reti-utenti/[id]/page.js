"use client";

import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import { Suspense, useEffect, useState } from "react";

import FormDefinizioni from "@/components/FormDefinizioni";
import Messaggio from "@/components/Messaggio";
import RisultatoAnalisi from "@/components/RisultatoAnalisi";
import TrattiTipici from "@/components/TrattiTipici";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { chiedi } from "@/lib/api";
import { nomeTipo } from "@/lib/metriche";
import { useBiglietto } from "@/lib/sessione";

// La pagina di una rete pubblicata da un utente: /reti-utenti/3
export default function PaginaReteUtente() {
  return (
    <Suspense fallback={<Messaggio>Caricamento…</Messaggio>}>
      <ReteUtente />
    </Suspense>
  );
}

function ReteUtente() {
  const { id } = useParams();
  const router = useRouter();
  const biglietto = useBiglietto();
  const [rete, setRete] = useState(null);
  const [io, setIo] = useState(null); // l'utente che ha fatto il login, per sapere se la rete è sua
  const [errore, setErrore] = useState("");
  const [modifica, setModifica] = useState(false);
  const [definizioni, setDefinizioni] = useState({});

  useEffect(() => {
    let attivo = true;
    chiedi(`/reti-utenti/${id}`)
      .then((dati) => {
        if (!attivo) return;
        setRete(dati);
        setDefinizioni(dati.definizioni);
      })
      .catch((e) => attivo && setErrore(e.stato === 404 ? "Questa rete non esiste." : "Non riesco a contattare il backend."));
    return () => {
      attivo = false;
    };
  }, [id]);

  useEffect(() => {
    if (!biglietto) return;
    let attivo = true;
    chiedi("/me")
      .then((dati) => attivo && setIo(dati))
      .catch(() => {});
    return () => {
      attivo = false;
    };
  }, [biglietto]);

  if (errore) return <Messaggio tipo="errore">{errore}</Messaggio>;
  if (!rete) return <Messaggio>Caricamento…</Messaggio>;

  const puoModificare = io && (io.id === rete.utente_id || io.ruolo === "admin");

  async function salvaDefinizioni() {
    try {
      const dati = await chiedi(`/reti-utenti/${id}/definizioni`, {
        method: "PUT",
        body: JSON.stringify({ definizioni }),
      });
      setRete(dati);
      setModifica(false);
    } catch (e) {
      setErrore(e.message);
    }
  }

  async function cancella() {
    if (!window.confirm("Vuoi cancellare questa rete? Non si può tornare indietro.")) return;
    try {
      await chiedi(`/reti-utenti/${id}`, { method: "DELETE" });
      router.push("/reti-utenti");
    } catch (e) {
      setErrore(e.message);
    }
  }

  return (
    <div className="space-y-6">
      <Link href="/reti-utenti" className="text-sm text-muted-foreground hover:underline">
        ← Reti degli utenti
      </Link>
      <section className="space-y-2">
        <h1 className="text-3xl font-bold tracking-tight">{rete.titolo}</h1>
        <p className="text-sm text-muted-foreground">
          {nomeTipo(rete.tipo)} · pubblicata da {rete.autore} il {new Date(rete.pubblicata_il).toLocaleDateString("it-IT")}
        </p>
        {rete.descrizione && <p className="max-w-3xl text-muted-foreground">{rete.descrizione}</p>}
        {puoModificare && (
          <div className="flex flex-wrap gap-2 pt-1">
            <Button variant="outline" size="sm" onClick={() => setModifica(!modifica)}>
              {modifica ? "Annulla" : "Modifica le definizioni"}
            </Button>
            <Button variant="outline" size="sm" onClick={cancella}>
              Cancella la rete
            </Button>
          </div>
        )}
      </section>

      {modifica && (
        <Card>
          <CardHeader>
            <CardTitle>Definizioni degli hub</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <FormDefinizioni hub={rete.analisi.hub} valori={definizioni} onCambia={setDefinizioni} />
            <Button onClick={salvaDefinizioni}>Salva le definizioni</Button>
          </CardContent>
        </Card>
      )}

      <RisultatoAnalisi analisi={rete.analisi} definizioni={rete.definizioni} />
      {/* Una rete di persone si può confrontare con i tratti tipici delle reti sociali */}
      {rete.tipo === "persone" && <TrattiTipici dominio="sociali" rete={rete.analisi.metriche} />}
    </div>
  );
}
