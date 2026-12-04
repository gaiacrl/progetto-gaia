// I tratti tipici di ogni tipo di rete, e una prova per vedere se una rete li ha.
// Servono a far vedere dei pattern: reti con lo stesso tipo di dati tendono ad avere la stessa forma.
//
// Ogni tratto ha:
//   testo:   il tratto, in parole semplici
//   prova:   riceve la rete (i valori delle metriche) e dice true (sì), false (no) o null (non si sa)
//   numeri:  i numeri che servono per giudicare, da mostrare accanto
//
// Le soglie sono le stesse delle spiegazioni (scripts/metriche.py): clustering "più alto del caso"
// da 1,5 volte, "mondo piccolo" fino a 6 passi. Per gli hub: il nodo più collegato ha almeno
// 10 volte i collegamenti di un nodo medio.

const num = (x, cifre = 2) =>
  x == null ? "?" : Number(x).toLocaleString("it-IT", { maximumFractionDigits: cifre });

const se = (valori, condizione) => (valori.some((v) => v == null) ? null : condizione());

const volteIlCaso = (r) =>
  r.clustering == null || !r.clustering_casuale ? null : r.clustering / r.clustering_casuale;

// I tratti, scritti una volta e riusati da più tipi di rete
const T = {
  triangoli: {
    testo: "Molti più triangoli di quanti ne farebbe il caso: chi ha un contatto in comune tende a collegarsi.",
    prova: (r) => se([volteIlCaso(r)], () => volteIlCaso(r) >= 1.5),
    numeri: (r) => `clustering ×${num(volteIlCaso(r), 1)} rispetto al caso`,
  },
  triangoliMoltissimi: {
    testo: "Moltissimi triangoli (almeno 3 volte il caso): chi lavora nello stesso gruppo è collegato con tutti gli altri.",
    prova: (r) => se([volteIlCaso(r)], () => volteIlCaso(r) >= 3),
    numeri: (r) => `clustering ×${num(volteIlCaso(r), 1)} rispetto al caso`,
  },
  triangoliComeIlCaso: {
    testo: "Pochi triangoli in più del caso: chi mangia le stesse prede non per questo si mangia a vicenda.",
    prova: (r) => se([volteIlCaso(r)], () => volteIlCaso(r) < 1.5),
    numeri: (r) => `clustering ×${num(volteIlCaso(r), 1)} rispetto al caso`,
  },
  assortativaPositiva: {
    testo: "Assortatività positiva: i nodi molto collegati si legano tra loro.",
    prova: (r) => se([r.assortativita], () => r.assortativita > 0),
    numeri: (r) => `assortatività ${num(r.assortativita)}`,
  },
  assortativaNegativa: {
    testo: "Assortatività negativa: i nodi molto collegati si legano a nodi poco collegati.",
    prova: (r) => se([r.assortativita], () => r.assortativita < 0),
    numeri: (r) => `assortatività ${num(r.assortativita)}`,
  },
  comunita: {
    testo: "Comunità ben riconoscibili (modularità almeno 0,3).",
    prova: (r) => se([r.modularita], () => r.modularita >= 0.3),
    numeri: (r) => `modularità ${num(r.modularita)}`,
  },
  mondoPiccolo: {
    testo: "Mondo piccolo: bastano pochi passi (6 o meno) per andare da un nodo a un altro.",
    prova: (r) => se([r.distanza_media], () => r.distanza_media <= 6),
    numeri: (r) => `${num(r.distanza_media, 1)} passi in media`,
  },
  dueGradi: {
    testo: "Quasi tutte le specie sono a due passi l'una dall'altra («due gradi di separazione»).",
    prova: (r) => se([r.distanza_media], () => r.distanza_media <= 2.5),
    numeri: (r) => `${num(r.distanza_media, 1)} passi in media`,
  },
  mondoGrande: {
    testo: "Molti passi per andare da un punto all'altro (più di 6): la rete è allungata sul territorio.",
    prova: (r) => se([r.distanza_media], () => r.distanza_media > 6),
    numeri: (r) => `${num(r.distanza_media, 1)} passi in media`,
  },
  hub: {
    testo: "Ha degli hub: pochi nodi con moltissimi collegamenti (almeno 10 volte la media).",
    prova: (r) => se([r.grado_massimo, r.grado_medio], () => r.grado_massimo >= 10 * r.grado_medio),
    numeri: (r) => `il più collegato ne ha ${num(r.grado_massimo, 0)}, la media è ${num(r.grado_medio, 1)}`,
  },
  nienteHub: {
    testo: "Niente grandi hub: anche il nodo più collegato ne ha meno di 10 volte la media.",
    prova: (r) => se([r.grado_massimo, r.grado_medio], () => r.grado_massimo < 10 * r.grado_medio),
    numeri: (r) => `il più collegato ne ha ${num(r.grado_massimo, 0)}, la media è ${num(r.grado_medio, 1)}`,
  },
  rada: {
    testo: "Molto rada: c'è meno del 5% dei collegamenti possibili.",
    prova: (r) => se([r.densita], () => r.densita < 0.05),
    numeri: (r) => `densità ${num(r.densita * 100)}%`,
  },
  fitta: {
    testo: "Fitta per essere una rete reale: almeno il 5% dei collegamenti possibili.",
    prova: (r) => se([r.densita], () => r.densita >= 0.05),
    numeri: (r) => `densità ${num(r.densita * 100)}%`,
  },
  pezzi: {
    testo: "Spezzata in tanti pezzi: gruppi di lavoro che non hanno mai collaborato con il resto.",
    prova: (r) => se([r.n_componenti], () => r.n_componenti > 1),
    numeri: (r) => `${num(r.n_componenti, 0)} pezzi`,
  },
  pochiCollegamenti: {
    testo: "Ogni nodo ha pochi collegamenti (meno di 4 in media): le linee costano.",
    prova: (r) => se([r.grado_medio], () => r.grado_medio < 4),
    numeri: (r) => `grado medio ${num(r.grado_medio, 1)}`,
  },
};

export const TRATTI = {
  sociali: {
    nome: "reti sociali",
    intro: "Persone (o animali) e le loro relazioni.",
    tratti: [T.triangoli, T.assortativaPositiva, T.comunita, T.mondoPiccolo],
  },
  collaborazioni: {
    nome: "reti di collaborazione",
    intro: "Persone collegate se hanno lavorato insieme.",
    tratti: [T.triangoliMoltissimi, T.assortativaPositiva, T.pezzi, T.mondoPiccolo],
  },
  biologia: {
    nome: "reti biologiche",
    intro: "Geni, proteine e molecole di un organismo.",
    tratti: [T.hub, T.assortativaNegativa, T.rada, T.mondoPiccolo],
  },
  neuroscienze: {
    nome: "reti del cervello",
    intro: "Neuroni o regioni del cervello.",
    tratti: [T.triangoli, T.mondoPiccolo, T.comunita],
  },
  ecologia: {
    nome: "reti alimentari",
    intro: "Chi mangia chi in un ecosistema.",
    tratti: [T.fitta, T.dueGradi, T.triangoliComeIlCaso, T.assortativaNegativa],
  },
  infrastrutture: {
    nome: "infrastrutture",
    intro: "Reti costruite sul territorio, come quella elettrica.",
    tratti: [T.nienteHub, T.pochiCollegamenti, T.mondoGrande, T.triangoli],
  },
};

export const FONTI_TRATTI = [
  "M. Newman, Networks: An Introduction (Oxford University Press, 2010), cap. 8.",
  "D. J. Watts e S. H. Strogatz, Nature 393, 440–442 (1998), per il mondo piccolo e la rete elettrica.",
  "R. J. Williams et al., PNAS 99, 12913–12916 (2002), per i due gradi di separazione nelle reti alimentari.",
];
