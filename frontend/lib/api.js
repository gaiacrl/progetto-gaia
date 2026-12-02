// Tutte le chiamate al backend passano da qui.

// L'indirizzo dell'API. In locale è il nostro FastAPI; online (domani) si cambia
// con la variabile d'ambiente NEXT_PUBLIC_API_URL, senza toccare il codice.
export const API = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

// Il biglietto del login (il token JWT) lo teniamo nel browser, in localStorage.
const CHIAVE = "biglietto";

export function leggiBiglietto() {
  if (typeof window === "undefined") return null; // durante la build non c'è il browser
  return localStorage.getItem(CHIAVE);
}

export function salvaBiglietto(biglietto) {
  localStorage.setItem(CHIAVE, biglietto);
  window.dispatchEvent(new Event("sessione")); // avvisa l'intestazione: ora sei dentro
}

export function esci() {
  localStorage.removeItem(CHIAVE);
  window.dispatchEvent(new Event("sessione"));
}

// Un errore che arriva dal backend, con il suo codice (401, 404, 409...).
export class ErroreApi extends Error {
  constructor(stato, messaggio) {
    super(messaggio);
    this.stato = stato;
  }
}

// chiedi("/reti") fa la richiesta, aggiunge il biglietto se c'è,
// e restituisce i dati. Se il backend risponde con un errore, lancia ErroreApi.
export async function chiedi(percorso, opzioni = {}) {
  const biglietto = leggiBiglietto();
  const risposta = await fetch(`${API}${percorso}`, {
    ...opzioni,
    headers: {
      "Content-Type": "application/json",
      ...(biglietto ? { Authorization: `Bearer ${biglietto}` } : {}),
    },
  });

  if (risposta.status === 401 && biglietto) esci(); // biglietto scaduto: si rientra

  if (!risposta.ok) {
    let messaggio = "Qualcosa non ha funzionato";
    try {
      const dati = await risposta.json();
      // FastAPI manda un testo per 400/401/404/409, una lista per 422 (dati non validi)
      messaggio = typeof dati.detail === "string" ? dati.detail : "Dati non validi";
    } catch {
      // la risposta non era JSON: teniamo il messaggio generico
    }
    throw new ErroreApi(risposta.status, messaggio);
  }

  if (risposta.status === 204) return null; // 204 = fatto, nessun contenuto
  return risposta.json();
}
