import Link from "next/link";

import BadgeDominio from "@/components/BadgeDominio";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { formatta } from "@/lib/metriche";

// Una scheda del catalogo. Riceve una rete come arriva da GET /reti (ReteBreve).
// "azione" è un pezzo in più facoltativo, per esempio il bottone "Togli" nei preferiti.
export default function CardRete({ rete, azione }) {
  return (
    // "relative" + il link con "after:absolute after:inset-0" (più sotto) rendono cliccabile tutta la scheda
    <Card className="relative flex h-full flex-col transition duration-200 hover:-translate-y-1 hover:scale-[1.02] hover:border-foreground/20 hover:shadow-md">
      <CardHeader>
        <div className="mb-1">
          <BadgeDominio dominio={rete.dominio} />
        </div>
        <CardTitle>
          <Link href={`/reti/${rete.id}`} className="after:absolute after:inset-0">
            {rete.titolo}
          </Link>
        </CardTitle>
        <CardDescription>
          {rete.n_nodi === null
            ? "Metriche non ancora calcolate"
            : `${formatta(rete.n_nodi)} nodi · ${formatta(rete.n_archi)} collegamenti`}
        </CardDescription>
      </CardHeader>
      <CardContent className="mt-auto flex flex-wrap items-center gap-1.5">
        {rete.tag.map((t) => (
          <Badge key={t.id} variant="outline">
            {t.nome}
          </Badge>
        ))}
        {/* "relative z-10": il bottone sta sopra il link della scheda, così resta cliccabile da solo */}
        {azione && <div className="relative z-10 ml-auto">{azione}</div>}
      </CardContent>
    </Card>
  );
}
