// Un riquadro per i momenti "senza dati": caricamento, errore, lista vuota.
// Così una pagina non resta mai bianca senza spiegazioni.
export default function Messaggio({ tipo = "info", children }) {
  const stile =
    tipo === "errore"
      ? "border-red-200 bg-red-50 text-red-900"
      : "border-border bg-muted/40 text-muted-foreground";
  return <div className={`rounded-lg border p-6 text-center text-sm ${stile}`}>{children}</div>;
}
