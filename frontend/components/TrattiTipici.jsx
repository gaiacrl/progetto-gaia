import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { FONTI_TRATTI, TRATTI } from "@/lib/tratti";

// "Com'è fatta di solito una rete di questo tipo, e questa lo è?"
// Per ogni tratto tipico del dominio mostra sì / no / non si sa, con i numeri che lo decidono.
export default function TrattiTipici({ dominio, rete }) {
  const tipo = TRATTI[dominio];
  if (!tipo) return null;

  const risultati = tipo.tratti.map((t) => ({ ...t, esito: t.prova(rete) }));
  const si = risultati.filter((t) => t.esito === true).length;
  const noti = risultati.filter((t) => t.esito !== null).length;

  return (
    <Card>
      <CardHeader>
        <CardTitle>Come sono fatte di solito le {tipo.nome}</CardTitle>
        <p className="text-sm text-muted-foreground">
          {tipo.intro} Questa rete ha {si} tratti tipici su {noti}.
          {si < noti && " Quando una rete non segue il suo tipo, vale la pena chiedersi perché."}
        </p>
      </CardHeader>
      <CardContent className="space-y-3">
        <ul className="space-y-2">
          {risultati.map((t) => (
            <li key={t.testo} className="flex gap-3">
              <span
                aria-label={t.esito === true ? "sì" : t.esito === false ? "no" : "non si sa"}
                className={`mt-0.5 flex size-6 shrink-0 items-center justify-center rounded-full text-sm font-semibold ${
                  t.esito === true
                    ? "bg-emerald-100 text-emerald-900"
                    : t.esito === false
                      ? "bg-rose-100 text-rose-900"
                      : "bg-muted text-muted-foreground"
                }`}
              >
                {t.esito === true ? "✓" : t.esito === false ? "✗" : "?"}
              </span>
              <div>
                <p>{t.testo}</p>
                <p className="text-sm text-muted-foreground">Qui: {t.numeri(rete)}</p>
              </div>
            </li>
          ))}
        </ul>
        <div className="border-t pt-3">
          <p className="text-sm font-medium">Fonti</p>
          <ul className="mt-1 list-disc space-y-1 pl-5 text-sm text-muted-foreground">
            {FONTI_TRATTI.map((f) => (
              <li key={f}>{f}</li>
            ))}
          </ul>
        </div>
      </CardContent>
    </Card>
  );
}
