import { COLORI_DOMINIO } from "@/lib/metriche";

// L'etichetta colorata del dominio: verde biologia, azzurro collaborazioni...
export default function BadgeDominio({ dominio }) {
  const colore = COLORI_DOMINIO[dominio.nome] ?? "bg-muted text-foreground";
  return (
    <span className={`rounded-full px-2.5 py-0.5 text-xs font-medium ${colore}`}>
      {dominio.nome}
    </span>
  );
}
