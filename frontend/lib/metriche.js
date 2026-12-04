// Le metriche che il sito mostra, con "cosa misura" in parole semplici.
// Le definizioni seguono M. Newman, Networks: An Introduction (2010).
//
// gruppo "dimensione": dipendono da quanto è grande la rete.
// gruppo "struttura": si possono confrontare anche tra reti di dimensioni diverse.
// tipo: come scrivere il numero ("percentuale", "volte", oppure un numero normale).
export const METRICHE = [
  {
    chiave: "n_nodi",
    gruppo: "dimensione",
    nome: "Nodi",
    cosa: "Quanti elementi ci sono nella rete: persone, proteine, regioni del cervello…",
  },
  {
    chiave: "n_archi",
    gruppo: "dimensione",
    nome: "Collegamenti",
    cosa: "Quante connessioni ci sono tra gli elementi.",
  },
  {
    chiave: "grado_medio",
    gruppo: "dimensione",
    nome: "Grado medio",
    cosa: "Con quanti altri nodi è collegato, in media, ogni nodo.",
  },
  {
    chiave: "densita",
    gruppo: "dimensione",
    nome: "Densità",
    tipo: "percentuale",
    cosa: "Quanti collegamenti ci sono, su tutti quelli possibili. Le reti reali sono quasi sempre rade.",
  },
  {
    chiave: "quota_componente_gigante",
    gruppo: "struttura",
    nome: "Componente principale",
    tipo: "percentuale",
    cosa: "Quanti nodi stanno nel pezzo più grande: 100% vuol dire tutta collegata.",
  },
  {
    chiave: "distanza_media",
    gruppo: "struttura",
    nome: "Distanza media",
    cosa: "Quanti passi servono, in media, per andare da un nodo a un altro. Pochi passi = \"mondo piccolo\".",
  },
  {
    chiave: "clustering",
    gruppo: "struttura",
    nome: "Clustering",
    cosa: "Quanto spesso due vicini di uno stesso nodo sono collegati anche tra loro (i triangoli).",
  },
  {
    chiave: "assortativita",
    gruppo: "struttura",
    nome: "Assortatività",
    cosa: "Se i nodi molto collegati si legano tra loro (positiva) o a nodi poco collegati (negativa). Va da −1 a 1.",
  },
  {
    chiave: "n_comunita",
    gruppo: "struttura",
    nome: "Comunità",
    cosa: "In quanti gruppi si divide il pezzo principale: nodi più collegati tra loro che con il resto.",
  },
  {
    chiave: "modularita",
    gruppo: "struttura",
    nome: "Modularità",
    cosa: "Quanto sono nette le comunità, da 0 (rete mescolata) a 1 (gruppi quasi separati).",
  },
];

// Come scrivere ogni valore che arriva dal confronto (anche quelli non nella lista sopra).
const TIPI = {
  densita: "percentuale",
  quota_componente_gigante: "percentuale",
  clustering_rispetto_al_caso: "volte",
};

export function tipoDi(chiave) {
  return TIPI[chiave];
}

// Numeri all'italiana: 1.419, 4,59, 13,9%, ×57,8. Un valore che manca diventa "non calcolabile".
export function formatta(valore, tipo) {
  if (valore === null || valore === undefined) return "non calcolabile";
  if (tipo === "percentuale") {
    return `${(valore * 100).toLocaleString("it-IT", { maximumFractionDigits: 2 })}%`;
  }
  if (tipo === "volte") return `×${valore.toLocaleString("it-IT", { maximumFractionDigits: 1 })}`;
  return valore.toLocaleString("it-IT", { maximumFractionDigits: 2 });
}

// Un colore per dominio. Le classi sono scritte per intero perché Tailwind
// le trova leggendo il codice: "bg-" + colore non funzionerebbe.
export const COLORI_DOMINIO = {
  biologia: "bg-emerald-100 text-emerald-900",
  collaborazioni: "bg-sky-100 text-sky-900",
  neuroscienze: "bg-violet-100 text-violet-900",
  sociali: "bg-amber-100 text-amber-900",
  ecologia: "bg-lime-100 text-lime-900",
  infrastrutture: "bg-slate-200 text-slate-900",
};

// I tipi di rete che un utente può pubblicare (lo stesso elenco del backend)
export const TIPI_RETE = [
  { valore: "argomenti", nome: "Argomenti di un esame o di un libro" },
  { valore: "persone", nome: "Relazioni tra persone" },
  { valore: "biologia", nome: "Biologia (geni, proteine, specie…)" },
  { valore: "altro", nome: "Altro" },
];
export const nomeTipo = (valore) => TIPI_RETE.find((t) => t.valore === valore)?.nome ?? "Altro";
