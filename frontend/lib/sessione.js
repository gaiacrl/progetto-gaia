"use client";

import { useSyncExternalStore } from "react";

import { leggiBiglietto } from "@/lib/api";

// useBiglietto() dice a un componente se l'utente è dentro (c'è il biglietto) o no,
// e lo ridisegna quando entra o esce. React rilegge localStorage quando arriva
// l'evento "sessione" (lo mandano salvaBiglietto ed esci in lib/api.js).

function iscriviti(avvisa) {
  window.addEventListener("sessione", avvisa);
  window.addEventListener("storage", avvisa); // login o logout in un'altra scheda
  return () => {
    window.removeEventListener("sessione", avvisa);
    window.removeEventListener("storage", avvisa);
  };
}

export function useBiglietto() {
  return useSyncExternalStore(iscriviti, leggiBiglietto, () => null);
}
