"use client";

import { Label } from "@/components/ui/label";

// Un riquadro di testo per la definizione di ogni hub. "valori" è un oggetto nome -> definizione.
export default function FormDefinizioni({ hub, valori, onCambia }) {
  return (
    <div className="space-y-3">
      <p className="text-sm text-muted-foreground">
        Facoltative. Scrivile con parole tue, oppure cita la fonte (per esempio Wikipedia): il testo di un libro
        non si può copiare in un sito pubblico.
      </p>
      {hub.map((h) => (
        <div key={h.nome} className="space-y-1">
          <Label htmlFor={`def-${h.nome}`}>{h.nome}</Label>
          <textarea
            id={`def-${h.nome}`}
            value={valori[h.nome] ?? ""}
            onChange={(e) => onCambia({ ...valori, [h.nome]: e.target.value })}
            rows={2}
            maxLength={1500}
            className="w-full rounded-md border bg-background p-2 text-sm"
          />
        </div>
      ))}
    </div>
  );
}
