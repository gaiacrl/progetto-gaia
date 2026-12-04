"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";

import FormDefinizioni from "@/components/FormDefinizioni";
import Messaggio from "@/components/Messaggio";
import RisultatoAnalisi from "@/components/RisultatoAnalisi";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { chiedi } from "@/lib/api";
import { TIPI_RETE } from "@/lib/metriche";
import { useBiglietto } from "@/lib/sessione";

// Un piccolo esempio: due gruppi di amici uniti da una sola amicizia (Carla–Giulia)
const ESEMPIO = `Anna,Bruno
Anna,Carla
Bruno,Carla
Bruno,Dario
Carla,Dario
Dario,Elena
Carla,Giulia
Giulia,Franco
Giulia,Hiro
Franco,Hiro
Franco,Ines
Hiro,Ines`;

// /analizza: chi usa il sito scrive o carica l'elenco dei collegamenti della sua rete
// e riceve le stesse metriche, spiegazioni e disegno delle reti del catalogo. Niente viene salvato.
export default function Analizza() {
  const [testo, setTesto] = useState("");
  const [intestazione, setIntestazione] = useState(false);
  const [risultato, setRisultato] = useState(null);
  const [errore, setErrore] = useState("");
  const [invio, setInvio] = useState(false);

  // Un file .csv o .txt: lo leggo nel browser e lo metto nel riquadro di testo
  async function caricaFile(evento) {
    const file = evento.target.files?.[0];
    if (!file) return;
    if (file.size > 1_000_000) {
      setErrore("Il file è troppo grande: al massimo 1 MB.");
      return;
    }
    setTesto(await file.text());
    setErrore("");
  }

  async function analizza(evento) {
    evento.preventDefault();
    setErrore("");
    setRisultato(null);
    setInvio(true);
    try {
      const dati = await chiedi("/analizza", { method: "POST", body: JSON.stringify({ testo, intestazione }) });
      setRisultato(dati);
    } catch (e) {
      setErrore(e.message);
    } finally {
      setInvio(false);
    }
  }

  return (
    <div className="space-y-6">
      <section className="space-y-2">
        <h1 className="text-3xl font-bold tracking-tight">Analizza la tua rete</h1>
        <p className="max-w-3xl text-muted-foreground">
          Scrivi o carica l’elenco dei collegamenti della tua rete: NetReader calcola le stesse metriche delle
          reti del catalogo, le spiega e la disegna. La rete non viene salvata.
        </p>
      </section>

      <Card>
        <CardHeader>
          <CardTitle>I collegamenti</CardTitle>
          <CardDescription>
            Un collegamento per riga: due nomi di nodi separati da virgola, punto e virgola, tab o spazio (per
            esempio <code>Anna,Bruno</code>). Se i nomi contengono spazi usa la virgola (<code>sintesi proteica,DNA</code>), se contengono virgole usa il punto e virgola. Va bene un file .csv o .txt esportato da Excel. Al massimo 5000 nodi
            e 20.000 collegamenti.
          </CardDescription>
        </CardHeader>
        <CardContent>
          <form onSubmit={analizza} className="space-y-4">
            <textarea
              value={testo}
              onChange={(e) => setTesto(e.target.value)}
              rows={10}
              placeholder={"Anna,Bruno\nBruno,Carla\nCarla,Anna"}
              className="w-full rounded-md border bg-background p-3 font-mono text-sm"
              aria-label="Elenco dei collegamenti"
              required
            />
            <div className="flex flex-wrap items-center gap-4">
              <Label className="cursor-pointer text-sm font-normal">
                <input type="file" accept=".csv,.txt,.tsv" onChange={caricaFile} className="text-sm" />
              </Label>
              <label className="flex items-center gap-2 text-sm">
                <input type="checkbox" checked={intestazione} onChange={(e) => setIntestazione(e.target.checked)} />
                La prima riga contiene i nomi delle colonne
              </label>
              <Button type="button" variant="outline" size="sm" onClick={() => setTesto(ESEMPIO)}>
                Prova con un esempio
              </Button>
            </div>
            {errore && <p className="text-sm text-red-700">{errore}</p>}
            <Button type="submit" disabled={invio || !testo.trim()}>
              {invio ? "Calcolo in corso…" : "Analizza"}
            </Button>
          </form>
        </CardContent>
      </Card>

      {invio && <Messaggio>Calcolo le metriche e il disegno: con una rete grande può volerci qualche secondo.</Messaggio>}

      {risultato && (
        <>
          <RisultatoAnalisi analisi={risultato} />
          <PubblicaRete testo={testo} intestazione={intestazione} hub={risultato.hub} />
        </>
      )}
    </div>
  );
}

// Pubblica la rete nella sezione "Reti degli utenti". Serve il login; sul sito si vede solo lo pseudonimo.
function PubblicaRete({ testo, intestazione, hub }) {
  const biglietto = useBiglietto();
  const router = useRouter();
  const [titolo, setTitolo] = useState("");
  const [descrizione, setDescrizione] = useState("");
  const [pseudonimo, setPseudonimo] = useState("");
  const [tipo, setTipo] = useState("argomenti");
  const [definizioni, setDefinizioni] = useState({});
  const [errore, setErrore] = useState("");
  const [invio, setInvio] = useState(false);
  const [secondi, setSecondi] = useState(0); // da quanto tempo sta pubblicando
  const [pubblicata, setPubblicata] = useState(null); // la rete salvata, quando ha finito

  // Mentre pubblica, conta i secondi: così si vede che sta lavorando
  useEffect(() => {
    if (!invio) return;
    const inizio = Date.now();
    const orologio = setInterval(() => setSecondi(Math.floor((Date.now() - inizio) / 1000)), 250);
    return () => clearInterval(orologio);
  }, [invio]);

  async function pubblica(evento) {
    evento.preventDefault();
    setErrore("");
    setSecondi(0);
    setInvio(true);
    try {
      const rete = await chiedi("/reti-utenti", {
        method: "POST",
        body: JSON.stringify({ testo, intestazione, titolo, descrizione, pseudonimo, tipo, definizioni }),
      });
      setPubblicata(rete);
      router.push(`/reti-utenti/${rete.id}`);
    } catch (e) {
      setErrore(e.message);
    } finally {
      setInvio(false);
    }
  }

  // Finito: lo diciamo subito, mentre la pagina della rete si carica
  if (pubblicata) {
    return (
      <Messaggio>
        <span className="block font-medium text-foreground">Finito: la rete è pubblicata.</span>
        Ti porto alla sua pagina…{" "}
        <Link href={`/reti-utenti/${pubblicata.id}`} className="underline">
          Se non si apre, clicca qui
        </Link>
        .
      </Messaggio>
    );
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle>Salva e pubblica questa rete</CardTitle>
        <CardDescription>
          La rete resta nella sezione «Reti degli utenti», visibile a tutti. Sul sito compare solo lo pseudonimo
          che scegli, oppure «Anonimo». Puoi cancellarla quando vuoi.
        </CardDescription>
      </CardHeader>
      <CardContent>
        {!biglietto ? (
          <p className="text-sm">
            Per pubblicare devi{" "}
            <Link href="/accedi" className="font-medium underline">
              accedere
            </Link>
            . Prima copia l’elenco dei collegamenti: dopo il login andrà incollato di nuovo.
          </p>
        ) : (
          <form onSubmit={pubblica} className="space-y-4">
            <div className="space-y-1.5">
              <Label htmlFor="titolo">Titolo</Label>
              <Input
                id="titolo"
                value={titolo}
                onChange={(e) => setTitolo(e.target.value)}
                maxLength={120}
                placeholder="Es. Argomenti di microbiologia (indice analitico)"
                required
              />
            </div>
            <div className="space-y-1.5">
              <Label htmlFor="tipo">Tipo di rete</Label>
              <select
                id="tipo"
                value={tipo}
                onChange={(e) => setTipo(e.target.value)}
                className="w-full rounded-md border bg-background p-2 text-sm"
              >
                {TIPI_RETE.map((t) => (
                  <option key={t.valore} value={t.valore}>
                    {t.nome}
                  </option>
                ))}
              </select>
            </div>
            <div className="space-y-1.5">
              <Label htmlFor="descrizione">Descrizione</Label>
              <textarea
                id="descrizione"
                value={descrizione}
                onChange={(e) => setDescrizione(e.target.value)}
                rows={3}
                maxLength={2000}
                placeholder="Cosa sono i nodi, cosa vuol dire un collegamento, da dove vengono i dati."
                className="w-full rounded-md border bg-background p-2 text-sm"
              />
            </div>
            <div className="space-y-1.5">
              <Label htmlFor="pseudonimo">Pseudonimo</Label>
              <Input
                id="pseudonimo"
                value={pseudonimo}
                onChange={(e) => setPseudonimo(e.target.value)}
                maxLength={40}
                placeholder="Lascia vuoto per pubblicare come «Anonimo»"
              />
            </div>
            <div className="space-y-1.5">
              <p className="text-sm font-medium">Definizioni degli hub</p>
              <FormDefinizioni hub={hub} valori={definizioni} onCambia={setDefinizioni} />
            </div>
            {errore && <p className="text-sm text-red-700">{errore}</p>}
            <Button type="submit" disabled={invio}>
              {invio ? `Pubblico… ${secondi} s` : "Pubblica"}
            </Button>
          </form>
        )}
      </CardContent>
    </Card>
  );
}
