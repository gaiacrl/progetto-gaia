"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";

import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { chiedi, salvaBiglietto } from "@/lib/api";

// Accedi o registrati, nella stessa pagina. Il modulo è come quello del Giorno 16:
// ogni campo ha il suo stato (value + onChange).
export default function Accedi() {
  const router = useRouter();
  const [modalita, setModalita] = useState("accedi"); // "accedi" oppure "registrati"
  const [nome, setNome] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [errore, setErrore] = useState("");
  const [invio, setInvio] = useState(false);

  const registrazione = modalita === "registrati";

  async function invia(evento) {
    evento.preventDefault(); // niente ricarica della pagina
    setErrore("");
    setInvio(true);
    try {
      if (registrazione) {
        // 1. POST /utenti: crea l'account (409 se l'email c'è già)
        await chiedi("/utenti", { method: "POST", body: JSON.stringify({ nome, email, password }) });
      }
      // 2. POST /login: in cambio di email e password arriva il biglietto
      const risposta = await chiedi("/login", { method: "POST", body: JSON.stringify({ email, password }) });
      salvaBiglietto(risposta.access_token);
      router.push("/preferiti");
    } catch (e) {
      setErrore(e.message);
    } finally {
      setInvio(false);
    }
  }

  return (
    <div className="mx-auto max-w-sm">
      <Card>
        <CardHeader>
          <CardTitle>{registrazione ? "Crea un account" : "Accedi"}</CardTitle>
          <CardDescription>Serve solo per salvare le reti nei tuoi preferiti.</CardDescription>
        </CardHeader>
        <CardContent>
          <form onSubmit={invia} className="space-y-4">
            {registrazione && (
              <div className="space-y-1.5">
                <Label htmlFor="nome">Nome</Label>
                <Input id="nome" value={nome} onChange={(e) => setNome(e.target.value)} required />
              </div>
            )}
            <div className="space-y-1.5">
              <Label htmlFor="email">Email</Label>
              <Input id="email" type="email" value={email} onChange={(e) => setEmail(e.target.value)} required />
            </div>
            <div className="space-y-1.5">
              <Label htmlFor="password">Password</Label>
              <Input
                id="password"
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                minLength={registrazione ? 8 : undefined}
                required
              />
              {registrazione && <p className="text-xs text-muted-foreground">Almeno 8 caratteri.</p>}
            </div>
            {errore && <p className="text-sm text-red-700">{errore}</p>}
            <Button type="submit" className="w-full" disabled={invio}>
              {invio ? "Un momento…" : registrazione ? "Crea l’account" : "Accedi"}
            </Button>
          </form>
          <button
            type="button"
            onClick={() => {
              setErrore("");
              setModalita(registrazione ? "accedi" : "registrati");
            }}
            className="mt-4 w-full text-center text-sm text-muted-foreground hover:underline"
          >
            {registrazione ? "Hai già un account? Accedi" : "Non hai un account? Registrati"}
          </button>
        </CardContent>
      </Card>
    </div>
  );
}
