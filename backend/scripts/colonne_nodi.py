"""Mostra quali informazioni hanno i nodi di ogni rete del catalogo (le colonne di nodes.csv).

Uso, dalla cartella backend con l'ambiente attivo:
    python -m scripts.colonne_nodi
"""
import csv
import io
import urllib.request
import zipfile

from scripts.importa_reti import RETI, URL_FILE


def main() -> None:
    for voce in RETI:
        url = URL_FILE.format(nome=voce["nome"], versione=voce["versione"])
        try:
            with urllib.request.urlopen(url, timeout=120) as risposta:
                dati = risposta.read()
            with zipfile.ZipFile(io.BytesIO(dati)) as archivio:
                nodi = next((f for f in archivio.namelist() if f.endswith("nodes.csv")), None)
                righe = list(csv.reader(io.StringIO(archivio.read(nodi).decode("utf-8")))) if nodi else []
        except Exception as errore:  # noqa: BLE001
            print(f"{voce['nome']}: ERRORE {errore}")
            continue
        if not righe:
            print(f"{voce['nome']}: nessun nodes.csv")
            continue
        intestazione = [c.strip().lstrip("#").strip() for c in righe[0]]
        esempi = righe[1:3]
        print(f"\n{voce['nome']}: {intestazione}")
        for riga in esempi:
            print("   ", [c[:40] for c in riga])
        # quanti valori diversi ha ogni colonna (per capire quali sono "gruppi")
        for i, colonna in enumerate(intestazione):
            if colonna in ("index", "_pos"):
                continue
            valori = {r[i] for r in righe[1:] if len(r) > i}
            if 1 < len(valori) <= 30:
                print(f"    {colonna}: {len(valori)} valori -> {sorted(valori)[:30]}")


if __name__ == "__main__":
    main()
