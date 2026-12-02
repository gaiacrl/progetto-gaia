"use client";

import { useEffect, useState } from "react";

import CardRete from "@/components/CardRete";
import Messaggio from "@/components/Messaggio";
import { Button } from "@/components/ui/button";
import { chiedi } from "@/lib/api";

// La pagina principale: il catalogo, con i filtri per dominio e per tag.
export default function Catalogo() {
  const [reti, setReti] = useState([]);
  const [domini, setDomini] = useState([]);
  const [tag, setTag] = useState([]);
  const [dominioScelto, setDominioScelto] = useState(null); // un id, oppure null = tutti
  const [tagScelto, setTagScelto] = useState(null); // un nome, oppure null = tutti
  const [caricamento, setCaricamento] = useState(true);
  const [errore, setErrore] = useState("");

  // Una volta sola, all'apertura: i domini e i tag per i filtri.
  useEffect(() => {
    chiedi("/domini").then(setDomini).catch(() => {});
    chiedi("/tag").then(setTag).catch(() => {});
  }, []);

  // Ogni volta che cambia un filtro: GET /reti con i parametri giusti.
  useEffect(() => {
    let attivo = true;
    const parametri = new URLSearchParams();
    if (dominioScelto !== null) parametri.set("dominio_id", dominioScelto);
    if (tagScelto !== null) parametri.set("tag", tagScelto);

    chiedi(`/reti?${parametri}`)
      .then((dati) => {
        if (!attivo) return;
        setReti(dati);
        setErrore("");
      })
      .catch(() => {
        if (attivo) setErrore("Non riesco a contattare il backend: è acceso?");
      })
      .finally(() => {
        if (attivo) setCaricamento(false);
      });
    return () => {
      attivo = false;
    };
  }, [dominioScelto, tagScelto]);

  function scegliDominio(id) {
    setCaricamento(true);
    setDominioScelto(id);
  }

  function scegliTag(nome) {
    setCaricamento(true);
    setTagScelto(tagScelto === nome ? null : nome); // un secondo clic lo toglie
  }

  function azzera() {
    setCaricamento(true);
    setDominioScelto(null);
    setTagScelto(null);
  }

  return (
    <div className="space-y-6">
      <section>
        <h1 className="text-3xl font-bold tracking-tight">Catalogo di Reti</h1>
        <p className="mt-2 max-w-2xl text-muted-foreground">
          Reti reali di biologia, cervello e relazioni, con ogni numero spiegato in parole semplici.
        </p>
      </section>

      <section className="space-y-3">
        <div className="flex flex-wrap gap-2">
          <Button
            size="sm"
            variant={dominioScelto === null ? "default" : "outline"}
            onClick={() => scegliDominio(null)}
          >
            Tutti i domini
          </Button>
          {domini.map((d) => (
            <Button
              key={d.id}
              size="sm"
              variant={dominioScelto === d.id ? "default" : "outline"}
              onClick={() => scegliDominio(d.id)}
              title={d.descrizione}
            >
              {d.nome}
            </Button>
          ))}
        </div>
        <div className="flex flex-wrap gap-1.5">
          {tag.map((t) => (
            <button
              key={t.id}
              onClick={() => scegliTag(t.nome)}
              className={`rounded-full border px-2.5 py-0.5 text-xs ${
                tagScelto === t.nome ? "bg-foreground text-background" : "hover:bg-muted"
              }`}
            >
              #{t.nome}
            </button>
          ))}
        </div>
      </section>

      {errore ? (
        <Messaggio tipo="errore">{errore}</Messaggio>
      ) : caricamento ? (
        <Messaggio>Caricamento…</Messaggio>
      ) : reti.length === 0 ? (
        <Messaggio>
          Nessuna rete con questi filtri.{" "}
          <button onClick={azzera} className="font-medium underline">
            Azzera i filtri
          </button>
        </Messaggio>
      ) : (
        <section className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {reti.map((rete) => (
            <CardRete key={rete.id} rete={rete} />
          ))}
        </section>
      )}
    </div>
  );
}
