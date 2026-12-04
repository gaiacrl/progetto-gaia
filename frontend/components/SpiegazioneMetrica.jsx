import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { formatta } from "@/lib/metriche";

// La spiegazione lunga di una metrica: si apre cliccando su una delle schede di "Struttura" o "Dimensione".
// Per ogni metrica: un piccolo esempio disegnato, cosa misura, come si calcola e cosa vuol dire in questa rete.
export default function SpiegazioneMetrica({ chiave, rete, onChiudi }) {
  const s = SPIEGAZIONI[chiave];
  if (!s) return null;
  return (
    <Card className="border-foreground/20">
      <CardHeader className="flex flex-row items-start justify-between gap-4">
        <CardTitle>{s.titolo}</CardTitle>
        <Button variant="outline" size="sm" onClick={onChiudi}>
          Chiudi
        </Button>
      </CardHeader>
      <CardContent className="grid gap-6 md:grid-cols-[320px_1fr]">
        <figure className="space-y-2">
          <svg viewBox="0 0 320 170" className="w-full rounded-md border bg-white" role="img" aria-label={s.didascalia}>
            {s.esempio}
          </svg>
          <figcaption className="text-xs text-muted-foreground">{s.didascalia}</figcaption>
        </figure>
        <div className="space-y-3 text-sm leading-relaxed">
          {s.testo.map((t) => (
            <p key={t}>{t}</p>
          ))}
          <p className="rounded-md bg-muted px-3 py-2 font-medium">{s.qui(rete)}</p>
        </div>
      </CardContent>
    </Card>
  );
}

// --- Pezzi per disegnare gli esempi ---
const BLU = "#0ea5e9";
const ARANCIO = "#f59e0b";
const VERDE = "#10b981";
const GRIGIO = "#a3a3a3";

function Nodo({ x, y, colore = BLU, r = 9 }) {
  return <circle cx={x} cy={y} r={r} fill={colore} stroke="#ffffff" strokeWidth={2} />;
}
function Linea({ a, b, colore = "#a3a3a3", spessore = 2, tratteggio }) {
  return (
    <line x1={a[0]} y1={a[1]} x2={b[0]} y2={b[1]} stroke={colore} strokeWidth={spessore} strokeDasharray={tratteggio} />
  );
}
function Scritta({ x, y, children, colore = "#404040" }) {
  return (
    <text x={x} y={y} textAnchor="middle" fontSize="12" fill={colore} fontFamily="inherit">
      {children}
    </text>
  );
}
// Disegna un piccolo grafo: posizioni dei nodi, collegamenti come coppie di indici, colori facoltativi
function Grafo({ p, archi, colori = [], coloreLinee }) {
  return (
    <>
      {archi.map(([a, b]) => (
        <Linea key={`${a}-${b}`} a={p[a]} b={p[b]} colore={coloreLinee} />
      ))}
      {p.map(([x, y], i) => (
        <Nodo key={i} x={x} y={y} colore={colori[i] ?? BLU} />
      ))}
    </>
  );
}

const pentagono = (cx, cy, r) =>
  [0, 1, 2, 3, 4].map((i) => [cx + r * Math.sin((i * 2 * Math.PI) / 5), cy - r * Math.cos((i * 2 * Math.PI) / 5)]);
const tutteLeCoppie = (n) => {
  const c = [];
  for (let a = 0; a < n; a++) for (let b = a + 1; b < n; b++) c.push([a, b]);
  return c;
};

const percento = (x) => formatta(x, "percentuale");

const SPIEGAZIONI = {
  n_nodi: {
    titolo: "Nodi: gli elementi della rete",
    didascalia: "Una rete con 5 nodi (i punti) e 5 collegamenti (le linee).",
    esempio: <Grafo p={[[60, 60], [140, 40], [230, 70], [110, 130], [260, 140]]} archi={[[0, 1], [1, 2], [0, 3], [1, 3], [2, 4]]} />,
    testo: [
      "Un nodo è un elemento della rete: una persona, una proteina, un neurone, una squadra. Cosa sia un nodo lo decide chi costruisce la rete, e cambia da rete a rete.",
      "Il numero di nodi dice quanto è grande la rete, ma da solo non dice niente sulla sua forma: per quella servono le metriche di Struttura.",
    ],
    qui: (r) => `In questa rete ci sono ${formatta(r.n_nodi)} nodi.`,
  },
  n_archi: {
    titolo: "Collegamenti: le relazioni tra i nodi",
    didascalia: "Le linee sono i collegamenti: qui 5, tra 5 nodi.",
    esempio: <Grafo p={[[60, 60], [140, 40], [230, 70], [110, 130], [260, 140]]} archi={[[0, 1], [1, 2], [0, 3], [1, 3], [2, 4]]} coloreLinee="#404040" />,
    testo: [
      "Un collegamento unisce due nodi quando tra loro c'è una relazione: due scienziati hanno firmato un articolo insieme, due squadre hanno giocato una partita, due proteine lavorano insieme nella cellula.",
      "Nel catalogo i collegamenti non hanno una direzione né un peso: tra due nodi o c'è o non c'è.",
    ],
    qui: (r) => `In questa rete ci sono ${formatta(r.n_archi)} collegamenti tra ${formatta(r.n_nodi)} nodi.`,
  },
  grado_medio: {
    titolo: "Grado medio: quanti collegamenti ha un nodo, in media",
    didascalia: "Il nodo arancione ha grado 3: è collegato a 3 nodi.",
    esempio: (
      <>
        <Grafo p={[[160, 85], [70, 40], [70, 130], [260, 85], [290, 30]]} archi={[[0, 1], [0, 2], [0, 3], [3, 4]]} colori={[ARANCIO]} />
        <Scritta x={160} y={125} colore={ARANCIO}>grado 3</Scritta>
      </>
    ),
    testo: [
      "Il grado di un nodo è il numero dei suoi collegamenti. Il grado medio è la media su tutti i nodi.",
      "Si calcola come 2 × collegamenti ÷ nodi: il 2 c'è perché ogni collegamento conta per tutti e due i nodi che unisce.",
    ],
    qui: (r) =>
      `In questa rete: 2 × ${formatta(r.n_archi)} ÷ ${formatta(r.n_nodi)} = ${formatta(r.grado_medio)}. Un nodo è collegato in media a circa ${formatta(Math.round(r.grado_medio))} altri.`,
  },
  densita: {
    titolo: "Densità: quanti collegamenti ci sono, su tutti quelli possibili",
    didascalia: "Due reti da 5 nodi: a sinistra 4 collegamenti su 10 possibili (40%), a destra tutti e 10 (100%).",
    esempio: (
      <>
        <Grafo p={pentagono(80, 80, 50)} archi={[[0, 1], [1, 2], [2, 3], [3, 4]]} />
        <Grafo p={pentagono(240, 80, 50)} archi={tutteLeCoppie(5)} />
        <Scritta x={80} y={160}>40%</Scritta>
        <Scritta x={240} y={160}>100%</Scritta>
      </>
    ),
    testo: [
      "Con n nodi, le coppie possibili sono n × (n − 1) ÷ 2: ognuna potrebbe avere un collegamento. La densità è il numero di collegamenti presenti diviso per quelli possibili.",
      "Le reti reali sono quasi sempre rade: ognuno di noi conosce una parte minuscola delle persone che esistono. Una densità bassa quindi è normale, non è un difetto.",
    ],
    qui: (r) => {
      const possibili = (r.n_nodi * (r.n_nodi - 1)) / 2;
      return `In questa rete: ${formatta(r.n_archi)} collegamenti su ${formatta(possibili)} possibili, cioè ${percento(r.densita)}.`;
    },
  },
  quota_componente_gigante: {
    titolo: "Componente principale: il pezzo più grande della rete",
    didascalia: "Due pezzi separati: quello blu (5 nodi) è la componente principale, quello grigio (2 nodi) è staccato.",
    esempio: (
      <>
        <Grafo p={[[50, 60], [120, 40], [170, 100], [90, 130], [40, 140]]} archi={[[0, 1], [1, 2], [0, 3], [3, 4], [2, 3]]} />
        <Grafo p={[[240, 70], [290, 120]]} archi={[[0, 1]]} colori={[GRIGIO, GRIGIO]} />
      </>
    ),
    testo: [
      "Una componente è un pezzo di rete in cui da ogni nodo si può arrivare a ogni altro seguendo i collegamenti. Se la rete è spezzata, ha più componenti.",
      "La componente principale è il pezzo più grande. La percentuale dice quanti nodi ci stanno: 100% vuol dire che la rete è tutta collegata. Le comunità e le distanze si misurano su questo pezzo.",
    ],
    qui: (r) =>
      r.n_componenti === 1
        ? "Questa rete è tutta collegata: un solo pezzo, con il 100% dei nodi."
        : `Questa rete è divisa in ${formatta(r.n_componenti)} pezzi. Il più grande contiene il ${percento(r.quota_componente_gigante)} dei nodi.`,
  },
  distanza_media: {
    titolo: "Distanza media: quanti passi servono tra due nodi",
    didascalia: "Da A a D servono 3 passi: la loro distanza è 3.",
    esempio: (
      <>
        <Grafo p={[[40, 90], [120, 50], [200, 90], [280, 50], [120, 140], [200, 140]]} archi={[[1, 4], [4, 5], [2, 5]]} />
        <Linea a={[40, 90]} b={[120, 50]} colore={ARANCIO} spessore={4} />
        <Linea a={[120, 50]} b={[200, 90]} colore={ARANCIO} spessore={4} />
        <Linea a={[200, 90]} b={[280, 50]} colore={ARANCIO} spessore={4} />
        <Nodo x={40} y={90} colore={ARANCIO} />
        <Nodo x={280} y={50} colore={ARANCIO} />
        <Scritta x={40} y={120}>A</Scritta>
        <Scritta x={280} y={30}>D</Scritta>
      </>
    ),
    testo: [
      "La distanza tra due nodi è il numero minimo di collegamenti da attraversare per andare dall'uno all'altro. La distanza media è la media su tutte le coppie di nodi.",
      "Il sito la calcola nel pezzo principale, partendo da un campione di 300 nodi per non metterci troppo. Quando è piccola rispetto al numero di nodi si parla di «mondo piccolo»: è l'idea dei «sei gradi di separazione».",
    ],
    qui: (r) =>
      r.distanza_media == null
        ? "In questa rete la distanza media non è calcolabile."
        : `In questa rete servono in media ${formatta(r.distanza_media)} passi per andare da un nodo a un altro.`,
  },
  clustering: {
    titolo: "Clustering: quante V si chiudono in un triangolo",
    didascalia: "A sinistra una V aperta: i due vicini di A non sono collegati. A destra si chiude in un triangolo.",
    esempio: (
      <>
        <Linea a={[80, 50]} b={[40, 130]} />
        <Linea a={[80, 50]} b={[120, 130]} />
        <Linea a={[40, 130]} b={[120, 130]} colore={ARANCIO} spessore={2} tratteggio="6 4" />
        <Nodo x={80} y={50} colore={ARANCIO} />
        <Nodo x={40} y={130} />
        <Nodo x={120} y={130} />
        <Scritta x={80} y={30}>A</Scritta>
        <Scritta x={80} y={160}>V aperta</Scritta>
        <Linea a={[240, 50]} b={[200, 130]} />
        <Linea a={[240, 50]} b={[280, 130]} />
        <Linea a={[200, 130]} b={[280, 130]} colore={VERDE} spessore={4} />
        <Nodo x={240} y={50} colore={ARANCIO} />
        <Nodo x={200} y={130} />
        <Nodo x={280} y={130} />
        <Scritta x={240} y={30}>A</Scritta>
        <Scritta x={240} y={160}>triangolo</Scritta>
      </>
    ),
    testo: [
      "Ogni volta che un nodo ha due vicini, i tre formano una «V». Se anche i due vicini sono collegati tra loro, la V si chiude in un triangolo. Esempio: Anna ha scritto con Bruno e con Carla; il triangolo c'è se anche Bruno e Carla hanno scritto insieme.",
      "Il clustering è la quota di V che si chiudono: triangoli chiusi ÷ tutte le V della rete. Va da 0 (nessun triangolo) a 1 (ogni V è chiusa).",
      "Da solo il numero dice poco: una rete fitta fa tanti triangoli anche per caso. Per questo il sito lo confronta con quello di una rete casuale con gli stessi gradi (Newman, eq. 8.24). Se è molto più alto, i gruppi chiusi sono reali.",
    ],
    qui: (r) => {
      if (r.clustering === 0)
        return "In questa rete il clustering è 0: è bipartita, i collegamenti uniscono solo nodi di due tipi diversi, quindi un triangolo non si può formare.";
      if (r.clustering == null) return "In questa rete il clustering non è calcolabile.";
      const base = `In questa rete il ${percento(r.clustering)} delle V si chiude in un triangolo.`;
      return r.clustering_casuale > 0
        ? `${base} In una rete casuale con gli stessi gradi sarebbe il ${percento(r.clustering_casuale)}: ${formatta(r.clustering / r.clustering_casuale, "volte")} il caso.`
        : base;
    },
  },
  assortativita: {
    titolo: "Assortatività: chi si lega a chi",
    didascalia: "A sinistra i nodi grandi sono collegati tra loro (positiva). A destra un nodo grande è collegato a nodi piccoli (negativa).",
    esempio: (
      <>
        <Linea a={[50, 60]} b={[110, 60]} />
        <Linea a={[50, 60]} b={[80, 120]} />
        <Linea a={[110, 60]} b={[80, 120]} />
        <Nodo x={50} y={60} r={14} colore={ARANCIO} />
        <Nodo x={110} y={60} r={14} colore={ARANCIO} />
        <Nodo x={80} y={120} r={14} colore={ARANCIO} />
        <Scritta x={80} y={160}>positiva</Scritta>
        {[[200, 50], [280, 50], [190, 120], [290, 120], [240, 140]].map(([x, y]) => (
          <Linea key={`${x}-${y}`} a={[240, 90]} b={[x, y]} />
        ))}
        <Nodo x={240} y={90} r={14} colore={ARANCIO} />
        {[[200, 50], [280, 50], [190, 120], [290, 120], [240, 140]].map(([x, y]) => (
          <Nodo key={`n${x}-${y}`} x={x} y={y} r={6} />
        ))}
        <Scritta x={240} y={165}>negativa</Scritta>
      </>
    ),
    testo: [
      "Guarda i due nodi alle estremità di ogni collegamento e si chiede: i nodi con tanti collegamenti tendono a legarsi ad altri con tanti collegamenti, o a nodi con pochi?",
      "Va da −1 a 1. Positiva: chi ha tanti contatti sta con chi ne ha tanti, come succede spesso nelle reti sociali. Negativa: i nodi molto collegati stanno con nodi poco collegati, come spesso nelle reti biologiche e tecnologiche. Vicino a 0: nessuna tendenza.",
    ],
    qui: (r) =>
      r.assortativita == null
        ? "In questa rete l'assortatività non è calcolabile: tutti i nodi hanno lo stesso numero di collegamenti."
        : `In questa rete l'assortatività è ${formatta(r.assortativita)}.`,
  },
  n_comunita: {
    titolo: "Comunità: i gruppi della rete",
    didascalia: "Due comunità: molti collegamenti dentro ogni gruppo, uno solo tra i due.",
    esempio: (
      <>
        <Grafo p={pentagono(85, 85, 45)} archi={[[0, 1], [1, 2], [2, 3], [3, 4], [4, 0], [0, 2], [1, 3]]} />
        <Grafo
          p={pentagono(235, 85, 45)}
          archi={[[0, 1], [1, 2], [2, 3], [3, 4], [4, 0], [0, 3], [2, 4]]}
          colori={[ARANCIO, ARANCIO, ARANCIO, ARANCIO, ARANCIO]}
        />
        <Linea a={pentagono(85, 85, 45)[1]} b={pentagono(235, 85, 45)[4]} colore="#404040" spessore={2} />
      </>
    ),
    testo: [
      "Una comunità è un gruppo di nodi con molti collegamenti tra loro e pochi verso il resto della rete: un laboratorio di ricerca, un gruppo di amici, una lega sportiva.",
      "Il sito le trova con il metodo di Louvain: parte con ogni nodo in un gruppo da solo e sposta i nodi nel gruppo dei vicini finché la modularità smette di salire. Le comunità sono contate nel pezzo principale della rete.",
    ],
    qui: (r) => `Il pezzo principale di questa rete si divide in ${formatta(r.n_comunita)} comunità.`,
  },
  modularita: {
    titolo: "Modularità: quanto sono nette le comunità",
    didascalia: "Gruppi quasi separati danno una modularità alta; gruppi molto collegati tra loro, una bassa.",
    esempio: (
      <>
        <Grafo p={pentagono(85, 85, 45)} archi={[[0, 1], [1, 2], [2, 3], [3, 4], [4, 0], [0, 2], [1, 3]]} />
        <Grafo
          p={pentagono(235, 85, 45)}
          archi={[[0, 1], [1, 2], [2, 3], [3, 4], [4, 0], [0, 3], [2, 4]]}
          colori={[ARANCIO, ARANCIO, ARANCIO, ARANCIO, ARANCIO]}
        />
        <Linea a={pentagono(85, 85, 45)[1]} b={pentagono(235, 85, 45)[4]} colore="#404040" spessore={2} />
      </>
    ),
    testo: [
      "La modularità è un voto alla divisione in comunità. Confronta quanti collegamenti ci sono dentro i gruppi con quanti ce ne sarebbero se la rete fosse collegata a caso.",
      "Va da 0 (nessuna divisione: la rete è mescolata) a circa 1 (gruppi quasi separati). Nelle reti reali con comunità chiare di solito sta tra 0,3 e 0,7.",
    ],
    qui: (r) => `In questa rete la modularità è ${formatta(r.modularita)}.`,
  },
};
