"use client";

import { useEffect, useMemo, useRef, useState } from "react";

import Messaggio from "@/components/Messaggio";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { chiedi } from "@/lib/api";

// Un colore per comunità: 0 è la comunità più grande. -1 (grigio) = le altre e i pezzi staccati.
const COLORI = ["#0ea5e9", "#f59e0b", "#10b981", "#8b5cf6", "#f43f5e", "#14b8a6", "#84cc16", "#d946ef"];
const GRIGIO = "#a3a3a3";
const LATO = 1000; // le posizioni arrivano da 0 a 1: le moltiplico per 1000

// Il disegno di una rete: ogni punto è un nodo, ogni linea un collegamento.
// Lo calcola lo script di importazione (scripts/disegno.py); qui lo leggiamo e lo disegniamo in SVG.
export default function DisegnoRete({ reteId }) {
  const [disegno, setDisegno] = useState(null);
  const [stato, setStato] = useState("caricamento"); // "caricamento", "ok", "assente" o "errore"

  useEffect(() => {
    let attivo = true;
    chiedi(`/reti/${reteId}/disegno`)
      .then((dati) => {
        if (!attivo) return;
        setDisegno(dati);
        setStato("ok");
      })
      .catch((e) => {
        if (attivo) setStato(e.stato === 404 ? "assente" : "errore");
      });
    return () => {
      attivo = false;
    };
  }, [reteId]);

  // I calcoli per disegnare si rifanno solo quando cambia il disegno, non a ogni aggiornamento della pagina
  const figura = useMemo(() => (disegno ? preparaFigura(disegno) : null), [disegno]);

  return (
    <Card>
      <CardHeader>
        <CardTitle>La rete disegnata</CardTitle>
      </CardHeader>
      <CardContent className="space-y-3">
        {stato === "caricamento" && <Messaggio>Caricamento del disegno…</Messaggio>}
        {stato === "errore" && <Messaggio tipo="errore">Non riesco a caricare il disegno.</Messaggio>}
        {stato === "assente" && (
          <p className="text-sm text-muted-foreground">
            Questa rete è troppo grande per essere disegnata qui: con migliaia di collegamenti diventerebbe
            una macchia illeggibile.
          </p>
        )}
        {figura && (
          <Tavola
            key={reteId}
            figura={figura}
            nomi={disegno.nomi}
            tipi={disegno.tipi}
            gruppi={disegno.gruppi}
            titoloGruppo={disegno.titolo_gruppo}
          />
        )}
      </CardContent>
    </Card>
  );
}

// Il disegno di una rete che non sta nel catalogo (pagina "Analizza"): i dati arrivano già pronti.
// "nomi" (facoltativo) è il nome di ogni nodo, nello stesso ordine dei nodi del disegno.
export function DisegnoDati({ disegno, nomi }) {
  const figura = useMemo(() => preparaFigura(disegno), [disegno]);
  return <Tavola figura={figura} nomi={nomi} />;
}

// Il disegno vero e proprio, con zoom e spostamento:
// - rotellina del mouse (o i bottoni + e −) per ingrandire, trascinare per spostarsi;
// - il viewBox dell'SVG è la "finestra" sul disegno: ingrandire = guardare un pezzo più piccolo;
// - clic su un nodo: si apre la sua scheda (nome, gruppo, collegamenti, vicini).
// "nomi" e "gruppi" (facoltativi) hanno una voce per nodo, nello stesso ordine dei nodi;
// i gruppi vengono dai dati (es. lo schieramento di un libro), "titoloGruppo" dice cosa sono.
function Tavola({ figura, nomi, tipi, gruppi, titoloGruppo }) {
  const [vista, setVista] = useState(figura.base); // la finestra attuale: x, y, larghezza, altezza
  const [sopra, setSopra] = useState(null); // il nodo sotto il mouse (la sua posizione nella lista), o null
  const [scelto, setScelto] = useState(null); // il nodo cliccato, o null
  const appenaTrascinato = useRef(false); // dopo un trascinamento il clic non deve scegliere un nodo
  const attivo = sopra ?? scelto; // il nodo da evidenziare: quello sotto il mouse, altrimenti quello cliccato
  // il nome, con il tipo tra parentesi nelle reti con due tipi di nodo: "BRCA1 (gene)"
  const nomeDi = (i) => `${nomi?.[i] ?? `nodo ${i + 1}`}${tipi?.[i] ? ` (${tipi[i]})` : ""}`;
  const [schermoIntero, setSchermoIntero] = useState(false);
  const svgRef = useRef(null);
  const contenitoreRef = useRef(null);
  const trascinamento = useRef(null);

  // Le V e i triangoli del nodo sotto il mouse: si ricalcolano solo quando cambia il nodo
  const vicinato = useMemo(() => (attivo !== null ? figura.vicinato(attivo) : null), [figura, attivo]);

  // Le comunità colorate, con il gruppo vero che prevale in ognuna (se i dati hanno dei gruppi)
  const legenda = useMemo(() => riassumiComunita(figura, gruppi), [figura, gruppi]);

  // Quanto siamo ingranditi: 1 = disegno intero, 0.25 = ingrandito 4 volte.
  // Serve per tenere sottili le linee e non far diventare enormi i punti quando si ingrandisce.
  const k = vista.w / figura.base.w;
  const spessore = figura.spessore * k;
  const scalaPunti = Math.sqrt(k);

  // Ingrandisce (fattore < 1) o rimpicciolisce (fattore > 1) tenendo fermo il punto (cx, cy)
  const zoomma = (fattore, cx, cy) => {
    setVista((v) => {
      const w = Math.min(Math.max(v.w * fattore, figura.base.w / 30), figura.base.w * 1.5);
      const f = w / v.w;
      return { x: cx - (cx - v.x) * f, y: cy - (cy - v.y) * f, w, h: v.h * f };
    });
  };
  const zoommaAlCentro = (fattore) => zoomma(fattore, vista.x + vista.w / 2, vista.y + vista.h / 2);

  // La rotellina: va registrata a mano per poter bloccare lo scorrimento della pagina
  useEffect(() => {
    const svg = svgRef.current;
    const suRotellina = (e) => {
      e.preventDefault();
      const punto = svg.createSVGPoint();
      punto.x = e.clientX;
      punto.y = e.clientY;
      const p = punto.matrixTransform(svg.getScreenCTM().inverse()); // da pixel dello schermo a coordinate del disegno
      zoomma(e.deltaY < 0 ? 0.8 : 1.25, p.x, p.y);
    };
    svg.addEventListener("wheel", suRotellina, { passive: false });
    return () => svg.removeEventListener("wheel", suRotellina);
  });

  // Lo schermo intero si può chiudere anche con Esc: ascoltiamo il browser per saperlo
  useEffect(() => {
    const cambio = () => setSchermoIntero(document.fullscreenElement === contenitoreRef.current);
    document.addEventListener("fullscreenchange", cambio);
    return () => document.removeEventListener("fullscreenchange", cambio);
  }, []);

  const inizioTrascina = (e) => {
    trascinamento.current = { sx: e.clientX, sy: e.clientY, vista, mosso: false };
  };
  const trascina = (e) => {
    const t = trascinamento.current;
    if (!t) return;
    const dx = e.clientX - t.sx;
    const dy = e.clientY - t.sy;
    if (!t.mosso && Math.hypot(dx, dy) < 4) return; // un clic non è un trascinamento
    t.mosso = true;
    const rett = svgRef.current.getBoundingClientRect();
    const scala = Math.max(t.vista.w / rett.width, t.vista.h / rett.height); // unità del disegno per pixel
    setVista({ ...t.vista, x: t.vista.x - dx * scala, y: t.vista.y - dy * scala });
  };
  const fineTrascina = () => {
    appenaTrascinato.current = Boolean(trascinamento.current?.mosso);
    trascinamento.current = null;
  };
  const scegli = (i) => {
    if (appenaTrascinato.current) return;
    setScelto(i === scelto ? null : i);
  };

  const cambiaSchermoIntero = () => {
    if (document.fullscreenElement) document.exitFullscreen();
    else contenitoreRef.current.requestFullscreen();
  };

  return (
    <div ref={contenitoreRef} className={schermoIntero ? "flex h-full flex-col gap-3 bg-background p-6" : "space-y-3"}>
      <div className="flex flex-wrap items-center gap-2">
        <Button variant="outline" size="sm" onClick={() => zoommaAlCentro(0.7)} aria-label="Ingrandisci">
          +
        </Button>
        <Button variant="outline" size="sm" onClick={() => zoommaAlCentro(1 / 0.7)} aria-label="Rimpicciolisci">
          −
        </Button>
        <Button variant="outline" size="sm" onClick={() => setVista(figura.base)}>
          Vedi tutta
        </Button>
        <Button variant="outline" size="sm" onClick={cambiaSchermoIntero}>
          {schermoIntero ? "Esci dallo schermo intero" : "Schermo intero"}
        </Button>
        <span className="text-xs text-muted-foreground">Rotellina per ingrandire, trascina per spostarti.</span>
      </div>

      <svg
        ref={svgRef}
        viewBox={`${vista.x} ${vista.y} ${vista.w} ${vista.h}`}
        className={`block w-full touch-none select-none rounded-md border bg-white ${
          schermoIntero ? "min-h-0 flex-1" : "h-[520px]"
        } cursor-grab active:cursor-grabbing`}
        role="img"
        aria-label={`Disegno della rete: ${figura.nodi.length} nodi`}
        onPointerDown={inizioTrascina}
        onPointerMove={trascina}
        onPointerUp={fineTrascina}
        onPointerLeave={fineTrascina}
        onClick={(e) => {
          if (e.target === svgRef.current && !appenaTrascinato.current) setScelto(null); // clic sul vuoto
        }}
      >
        <path d={figura.linee} stroke="#d4d4d4" strokeWidth={spessore} fill="none" />
        {vicinato && (
          <>
            {/* V aperte: due vicini NON collegati tra loro (tratteggio arancione) */}
            <path
              d={vicinato.aperte}
              stroke="#f59e0b"
              strokeWidth={spessore * 2}
              strokeDasharray={`${spessore * 6} ${spessore * 4}`}
              fill="none"
            />
            {/* i collegamenti del nodo, più scuri */}
            <path d={vicinato.suoi} stroke="#404040" strokeWidth={spessore * 2} fill="none" />
            {/* triangoli chiusi: due vicini collegati anche tra loro (verde) */}
            <path d={vicinato.chiuse} stroke="#10b981" strokeWidth={spessore * 3} fill="none" />
          </>
        )}
        {figura.nodi.map((n, i) => {
          const r = n.r * scalaPunti * (i === attivo ? 1.8 : 1);
          const eventi = {
            onMouseEnter: () => setSopra(i),
            onMouseLeave: () => setSopra(null),
            onClick: () => scegli(i),
          };
          // Nelle reti con due tipi di nodo, il secondo tipo è un quadrato
          if (n.quadrato) {
            return (
              <rect
                key={i}
                x={n.x - r * 0.9}
                y={n.y - r * 0.9}
                width={r * 1.8}
                height={r * 1.8}
                fill={n.colore}
                stroke={i === attivo ? "#0a0a0a" : "#ffffff"}
                strokeWidth={r / 4}
                className="cursor-pointer"
                {...eventi}
              />
            );
          }
          return (
            <circle
              key={i}
              cx={n.x}
              cy={n.y}
              r={r}
              fill={n.colore}
              stroke={i === attivo ? "#0a0a0a" : "#ffffff"}
              strokeWidth={r / 4}
              className="cursor-pointer"
              {...eventi}
            />
          );
        })}
      </svg>

      <p className="min-h-10 text-center text-sm font-medium">
        {vicinato
          ? `${nomi ? `«${nomeDi(attivo)}». ` : ""}${gruppi?.[attivo] ? `${titoloGruppo ?? "Gruppo"}: ${gruppi[attivo]}. ` : ""}${vicinato.frase}`
          : ""}
      </p>

      {scelto !== null && (
        <SchedaNodo
          i={scelto}
          figura={figura}
          nomeDi={nomeDi}
          gruppo={gruppi?.[scelto]}
          titoloGruppo={titoloGruppo}
          onScegli={setScelto}
        />
      )}

      {figura.forme.length === 2 && (
        <p className="text-sm">
          <span className="mr-1 inline-block size-3 rounded-full bg-neutral-400 align-middle" /> {figura.forme[0]}
          <span className="mr-1 ml-4 inline-block size-3 bg-neutral-400 align-middle" /> {figura.forme[1]}
          <span className="text-muted-foreground">
            {" "}· La rete ha due tipi di nodo: i collegamenti uniscono sempre un nodo di un tipo a uno dell’altro.
          </span>
        </p>
      )}

      <Legenda legenda={legenda} titoloGruppo={gruppi ? titoloGruppo : null} />
      {!schermoIntero && (
        <>
          <p className="text-sm text-muted-foreground">
            Ogni punto è un nodo, ogni linea un collegamento. I punti più grandi hanno più collegamenti. I colori
            sono le comunità trovate con il metodo di Louvain: le otto più grandi hanno un colore, le altre e i
            pezzi staccati dalla rete principale sono grigi. Clicca un punto per aprire la sua scheda.
          </p>
          <p className="text-sm text-muted-foreground">
            Passa sopra un punto per vedere il suo clustering. Ogni coppia di suoi vicini forma una «V» con lui: se
            i due vicini sono collegati anche tra loro, la V si chiude in un{" "}
            <span className="font-medium text-emerald-600">triangolo (linea verde)</span>, altrimenti resta{" "}
            <span className="font-medium text-amber-600">aperta (tratteggio arancione)</span>. Il clustering della
            rete mette insieme questo conteggio per tutti i nodi.
          </p>
        </>
      )}
    </div>
  );
}

// Trasforma i numeri dell'API in coordinate, raggi e colori per l'SVG.
function preparaFigura({ nodi, archi, tipi }) {
  // Nelle reti con due tipi di nodo (es. malattie e geni): il primo tipo che compare è un cerchio, l'altro un quadrato
  const forme = tipi ? [...new Set(tipi.filter(Boolean))] : [];
  const gradoMassimo = Math.max(...nodi.map((n) => n[3]), 1);
  // Più nodi ci sono, più i punti devono essere piccoli per non coprirsi
  const base = nodi.length > 800 ? 3 : nodi.length > 150 ? 5 : 9;

  const punti = nodi.map(([x, y, comunita, grado], i) => ({
    quadrato: forme.length === 2 && tipi[i] === forme[1],
    x: x * LATO,
    y: y * LATO,
    r: base * (0.6 + 1.4 * Math.sqrt(grado / gradoMassimo)),
    colore: comunita >= 0 ? COLORI[comunita] : GRIGIO,
    comunita,
    grado,
  }));

  // Tutte le linee in un solo <path>: molto più leggero di migliaia di <line>
  const linee = archi
    .map(([a, b]) => `M${punti[a].x.toFixed(1)} ${punti[a].y.toFixed(1)}L${punti[b].x.toFixed(1)} ${punti[b].y.toFixed(1)}`)
    .join("");

  // La cornice stretta attorno ai punti, con un po' di margine
  const xs = punti.map((p) => p.x);
  const ys = punti.map((p) => p.y);
  const margine = base * 3;
  const x0 = Math.min(...xs) - margine;
  const y0 = Math.min(...ys) - margine;
  const larghezza = Math.max(...xs) - x0 + margine;
  const altezza = Math.max(...ys) - y0 + margine;

  // Per ogni nodo, l'elenco dei suoi collegamenti: serve per evidenziarli quando ci passi sopra
  const vicini = punti.map(() => []);
  archi.forEach(([a, b]) => {
    vicini[a].push(b);
    vicini[b].push(a);
  });
  const collegati = new Set(archi.map(([a, b]) => (a < b ? `${a}-${b}` : `${b}-${a}`)));
  const linea = (a, b) =>
    `M${punti[a].x.toFixed(1)} ${punti[a].y.toFixed(1)}L${punti[b].x.toFixed(1)} ${punti[b].y.toFixed(1)}`;

  // Le V di un nodo: tutte le coppie dei suoi vicini. Chiusa = i due vicini sono collegati (triangolo).
  const vicinato = (i) => {
    const v = vicini[i];
    const k = v.length;
    let chiuse = "";
    let aperte = "";
    let nChiuse = 0;
    for (let x = 0; x < k; x++) {
      for (let y = x + 1; y < k; y++) {
        const [a, b] = v[x] < v[y] ? [v[x], v[y]] : [v[y], v[x]];
        if (collegati.has(`${a}-${b}`)) {
          chiuse += linea(a, b);
          nChiuse++;
        } else if (k <= 15) {
          aperte += linea(a, b); // con troppi vicini le V aperte diventerebbero una macchia: non le disegno
        }
      }
    }
    const nV = (k * (k - 1)) / 2;
    const parola = k === 1 ? "collegamento" : "collegamenti";
    const frase =
      k < 2
        ? `Questo nodo ha ${k} ${parola}: con meno di due vicini non ci sono V, quindi niente clustering.`
        : `Questo nodo ha ${k} ${parola}, cioè ${nV} V. Di queste, ${nChiuse} si chiudono in un triangolo e ` +
          `${nV - nChiuse} restano aperte: clustering del nodo ${(nChiuse / nV).toLocaleString("it-IT", { maximumFractionDigits: 2 })}.` +
          (k > 15 ? " (Le V aperte non sono disegnate: sarebbero troppe.)" : "");
    return { suoi: v.map((j) => linea(i, j)).join(""), chiuse, aperte, frase };
  };

  return {
    nodi: punti,
    forme,
    linee,
    vicini,
    vicinato,
    spessore: nodi.length > 800 ? 0.6 : 1.2,
    base: { x: x0, y: y0, w: larghezza, h: altezza }, // la finestra che mostra il disegno intero
  };
}

// Per ogni comunità colorata: quanti nodi ha e, se i dati hanno dei gruppi veri, quale gruppo prevale.
// Le comunità le trova l'algoritmo solo dai collegamenti: confrontarle con i gruppi veri mostra
// se l'algoritmo ha "ritrovato" qualcosa di reale.
function riassumiComunita(figura, gruppi) {
  return COLORI.map((colore, c) => {
    const membri = figura.nodi.map((n, i) => (n.comunita === c ? i : -1)).filter((i) => i >= 0);
    if (membri.length === 0) return null;
    let prevale = null;
    if (gruppi) {
      const conta = {};
      let conGruppo = 0;
      membri.forEach((i) => {
        if (gruppi[i]) {
          conta[gruppi[i]] = (conta[gruppi[i]] ?? 0) + 1;
          conGruppo++;
        }
      });
      const [nome, quanti] = Object.entries(conta).sort((a, b) => b[1] - a[1])[0] ?? [];
      if (nome) prevale = { nome, quota: quanti / conGruppo };
    }
    return { colore, n: membri.length, prevale };
  }).filter(Boolean);
}

function Legenda({ legenda, titoloGruppo }) {
  if (legenda.length === 0) return null;
  return (
    <div className="space-y-2">
      <p className="text-sm font-medium">
        Le comunità{titoloGruppo ? ` e il ${titoloGruppo.toLowerCase()} che prevale in ognuna` : ""}
      </p>
      <ul className="flex flex-wrap gap-x-4 gap-y-1 text-sm">
        {legenda.map((c) => (
          <li key={c.colore} className="flex items-center gap-1.5">
            <span className="inline-block size-3 rounded-full" style={{ backgroundColor: c.colore }} />
            {c.n} nodi
            {c.prevale &&
              ` · ${Math.round(c.prevale.quota * 100)}% ${c.prevale.nome}`}
          </li>
        ))}
      </ul>
      {titoloGruppo && (
        <p className="text-sm text-muted-foreground">
          Le comunità le trova l’algoritmo guardando solo i collegamenti; il {titoloGruppo.toLowerCase()} invece
          viene dai dati. Se in una comunità un gruppo arriva quasi al 100%, l’algoritmo ha ritrovato da solo
          una divisione reale.
        </p>
      )}
    </div>
  );
}

// La scheda del nodo cliccato: chi è, a che gruppo appartiene, quanti collegamenti ha e chi sono i suoi vicini.
function SchedaNodo({ i, figura, nomeDi, gruppo, titoloGruppo, onScegli }) {
  const nodo = figura.nodi[i];
  const vicini = [...figura.vicini[i]].sort((a, b) => figura.nodi[b].grado - figura.nodi[a].grado);
  const mostrati = vicini.slice(0, 40);
  return (
    <div className="space-y-2 rounded-lg border p-4">
      <div className="flex items-start justify-between gap-3">
        <div>
          <p className="text-lg font-semibold">{nomeDi(i)}</p>
          <p className="text-sm text-muted-foreground">
            {nodo.grado} {nodo.grado === 1 ? "collegamento" : "collegamenti"} ·{" "}
            {nodo.comunita >= 0 ? (
              <>
                comunità{" "}
                <span className="inline-block size-2.5 rounded-full align-middle" style={{ backgroundColor: nodo.colore }} />
              </>
            ) : (
              "fuori dalle comunità colorate"
            )}
            {gruppo && ` · ${titoloGruppo ?? "Gruppo"}: ${gruppo}`}
          </p>
        </div>
        <Button variant="ghost" size="sm" onClick={() => onScegli(null)} aria-label="Chiudi la scheda">
          ✕
        </Button>
      </div>
      {vicini.length > 0 && (
        <div>
          <p className="text-sm font-medium">
            I suoi vicini{vicini.length > mostrati.length ? ` (i ${mostrati.length} più collegati su ${vicini.length})` : ""}
          </p>
          <div className="mt-1 flex flex-wrap gap-1.5">
            {mostrati.map((j) => (
              <button
                key={j}
                type="button"
                onClick={() => onScegli(j)}
                className="rounded-full border px-2 py-0.5 text-xs hover:bg-muted"
              >
                <span
                  className="mr-1 inline-block size-2 rounded-full align-middle"
                  style={{ backgroundColor: figura.nodi[j].colore }}
                />
                {nomeDi(j)}
              </button>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
