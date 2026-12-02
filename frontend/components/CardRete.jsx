import Link from "next/link";

import BadgeDominio from "@/components/BadgeDominio";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { formatta } from "@/lib/metriche";

// Una scheda del catalogo. Riceve una rete come arriva da GET /reti (ReteBreve).
// "azione" è un pezzo in più facoltativo, per esempio il bottone "Togli" nei preferiti.
export default function CardRete({ rete, azione }) {
  return (
    <Card className="flex h-full flex-col">
      <CardHeader>
        <div className="mb-1">
          <BadgeDominio dominio={rete.dominio} />
        </div>
        <CardTitle>
          <Link href={`/reti/${rete.id}`} className="hover:underline">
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
        {azione && <div className="ml-auto">{azione}</div>}
      </CardContent>
    </Card>
  );
}
