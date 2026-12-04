"""Scarica le reti da Netzschleuder, calcola le metriche e le salva nel database.

Uso, dalla cartella del progetto con l'ambiente attivo:
    python -m scripts.importa_reti

Si può rilanciare: le reti già presenti vengono aggiornate, non duplicate.
Le reti nuove si aggiungono scrivendole nell'elenco RETI qui sotto.
"""
import csv
import io
import urllib.request
import zipfile
from datetime import UTC, datetime

import networkx as nx
from sqlalchemy import select

from app.database import SessionLocal
from app.modelli import DominioDB, ReteDB, TagDB
from scripts.definizioni_hub import DEFINIZIONI
from scripts.disegno import calcola_disegno
from scripts.metriche import calcola_metriche, genera_spiegazione, trova_hub
from scripts.nodi import NODI, nomi_e_gruppi
from scripts.storie import STORIE

# Il catalogo. "versione" è il nome del file su Netzschleuder: di solito uguale
# al nome della rete, ma alcune voci contengono più reti (es. il connettoma).
RETI = [
    {"nome": "diseasome", "versione": "diseasome", "titolo": "Malattie e geni",
         "dominio": "biologia", "tag": ["malattie", "geni", "bipartita"], "bipartita": True,
         "descrizione": "Malattie genetiche e geni umani: una malattia è collegata a un gene se "
                     "mutazioni di quel gene sono associate alla malattia."},
    {"nome": "collins_yeast", "versione": "collins_yeast", "titolo": "Proteine del lievito",
         "dominio": "biologia", "tag": ["proteine", "lievito"],
         "descrizione": "Interazioni tra proteine nel lievito di birra: due proteine sono collegate "
                     "se lavorano insieme nella cellula."},
    {"nome": "budapest_connectome", "versione": "all_20k", "titolo": "Connettoma umano",
         "dominio": "neuroscienze", "tag": ["cervello"],
         "descrizione": "Regioni del cervello umano: due regioni sono collegate se le unisce un fascio "
                     "di fibre nervose. Rete di consenso costruita dalle risonanze di 477 adulti sani."},
    {"nome": "celegansneural", "versione": "celegansneural", "titolo": "Neuroni del verme C. elegans",
         "dominio": "neuroscienze", "tag": ["neuroni"],
         "descrizione": "Il sistema nervoso del verme C. elegans, uno dei primi mappati per intero: "
                     "due neuroni sono collegati se c'è una connessione nervosa tra loro."},
    {"nome": "netscience", "versione": "netscience", "titolo": "Collaborazioni in network science",
         "dominio": "collaborazioni", "tag": ["co-autori", "scienza"],
         "descrizione": "Scienziati che studiano le reti: due persone sono collegate se hanno firmato "
                     "almeno un articolo insieme."},
    {"nome": "jazz_collab", "versione": "jazz_collab", "titolo": "Collaborazioni nel jazz",
         "dominio": "collaborazioni", "tag": ["musica"],
         "descrizione": "Gruppi jazz: due gruppi sono collegati se hanno avuto almeno un musicista in comune."},
    {"nome": "karate", "versione": "77", "titolo": "Club di karate",
         "dominio": "sociali", "tag": ["amicizie"],
         "descrizione": "I 34 membri di un club di karate universitario, collegati se si frequentavano "
                     "anche fuori dal club. Durante lo studio il club si divise in due."},
    {"nome": "dolphins", "versione": "dolphins", "titolo": "Delfini",
         "dominio": "sociali", "tag": ["animali"],
         "descrizione": "Un gruppo di delfini in Nuova Zelanda: due delfini sono collegati se venivano "
                     "visti insieme più spesso di quanto succederebbe per caso."},
    {"nome": "lesmis", "versione": "lesmis", "titolo": "Personaggi dei Miserabili",
         "dominio": "sociali", "tag": ["letteratura"],
         "descrizione": "I personaggi del romanzo di Victor Hugo: due personaggi sono collegati se "
                     "compaiono nello stesso capitolo."},
    {"nome": "football", "versione": "football", "titolo": "Football universitario",
     "dominio": "sociali", "tag": ["sport"],
     "descrizione": "Le squadre di football americano universitario nella stagione 2000: due squadre "
                    "sono collegate se hanno giocato una contro l'altra."},

    # --- Reti aggiunte dopo: più biologia, ecologia e una rete tecnologica di confronto ---
    {"nome": "ecoli_transcription", "versione": "v1.1", "titolo": "Regolazione dei geni in E. coli",
     "dominio": "biologia", "tag": ["geni", "regolazione", "batteri"],
     "descrizione": "Gruppi di geni (operoni) del batterio Escherichia coli: due nodi sono collegati se "
                    "uno produce un fattore di trascrizione che accende o spegne l'altro."},
    {"nome": "yeast_transcription", "versione": "yeast_transcription", "titolo": "Regolazione dei geni nel lievito",
     "dominio": "biologia", "tag": ["geni", "regolazione", "lievito"],
     "descrizione": "Geni del lievito di birra: due geni sono collegati se uno codifica un fattore di "
                    "trascrizione che regola l'altro. Utile da confrontare con quella di E. coli."},
    {"nome": "celegans_metabolic", "versione": "celegans_metabolic", "titolo": "Metabolismo del verme C. elegans",
     "dominio": "biologia", "tag": ["metabolismo"],
     "descrizione": "Le molecole del metabolismo del verme C. elegans: due molecole sono collegate se "
                    "partecipano alla stessa reazione chimica."},
    {"nome": "interactome_vidal", "versione": "HI-I-05", "titolo": "Proteine umane",
     "dominio": "biologia", "tag": ["proteine"],
     "descrizione": "Una delle prime mappe delle proteine umane: due proteine sono collegate se in "
                    "laboratorio si legano l'una all'altra (saggio a due ibridi in lievito)."},
    {"nome": "reactome", "versione": "reactome", "titolo": "Reazioni delle proteine umane (Reactome)",
     "dominio": "biologia", "tag": ["proteine"],
     "descrizione": "Proteine umane collegate se partecipano alle stesse reazioni o agli stessi complessi, "
                    "secondo il database Reactome, curato a mano da biologi."},
    {"nome": "malaria_genes", "versione": "HVR_6", "titolo": "Geni del parassita della malaria",
     "dominio": "biologia", "tag": ["geni", "parassiti"],
     "descrizione": "I geni var di Plasmodium falciparum, il parassita della malaria: due geni sono "
                    "collegati se condividono un tratto di sequenza in una delle loro regioni più variabili."},
    {"nome": "messal_shale", "versione": "messal_shale", "titolo": "Rete alimentare fossile di Messel",
     "dominio": "ecologia", "tag": ["reti alimentari", "fossili"],
     "descrizione": "Un lago e la foresta intorno, in Germania, 48 milioni di anni fa, ricostruiti dai "
                    "fossili: due organismi sono collegati se uno si nutre dell'altro."},
    {"nome": "foodweb_little_rock", "versione": "foodweb_little_rock", "titolo": "Rete alimentare del Little Rock Lake",
     "dominio": "ecologia", "tag": ["reti alimentari"],
     "descrizione": "Le specie di un lago del Wisconsin (USA): due specie sono collegate se una si nutre "
                    "dell'altra. È una delle reti alimentari più dettagliate mai costruite."},
    {"nome": "polbooks", "versione": "polbooks", "titolo": "Libri di politica americana",
     "dominio": "sociali", "tag": ["libri", "politica"],
     "descrizione": "Libri sulla politica degli Stati Uniti venduti su Amazon: due libri sono collegati "
                    "se vengono comprati spesso dalle stesse persone."},
    {"nome": "power", "versione": "power", "titolo": "Rete elettrica degli Stati Uniti",
     "dominio": "infrastrutture", "tag": ["energia"],
     "descrizione": "La rete elettrica ad alta tensione degli stati occidentali degli Stati Uniti: "
                    "centrali, trasformatori e stazioni, collegati se li unisce una linea."},
]

URL_FILE = "https://networks.skewed.de/net/{nome}/files/{versione}.csv.zip"
URL_PAGINA = "https://networks.skewed.de/net/{nome}"


def scarica_grafo(nome: str, versione: str) -> tuple[nx.Graph, dict]:
    """Scarica lo zip CSV da Netzschleuder e costruisce una rete non diretta e semplice.

    Restituisce anche le informazioni sui nodi (le colonne di nodes.csv, es. il nome):
    {numero del nodo: {"name": "...", ...}}.
    """
    url = URL_FILE.format(nome=nome, versione=versione)
    with urllib.request.urlopen(url, timeout=120) as risposta:
        dati = risposta.read()

    g = nx.Graph()
    colonne = {}
    with zipfile.ZipFile(io.BytesIO(dati)) as archivio:
        file_nomi = archivio.namelist()
        # nodes.csv serve per non perdere i nodi senza collegamenti, e per i nomi dei nodi
        nodi = next((f for f in file_nomi if f.endswith("nodes.csv")), None)
        if nodi:
            intestazione = None
            for riga in csv.reader(io.StringIO(archivio.read(nodi).decode("utf-8"))):
                if not riga:
                    continue
                if riga[0].lstrip().startswith("#"):   # la prima riga: i nomi delle colonne
                    intestazione = [c.strip().lstrip("#").strip() for c in riga]
                    continue
                g.add_node(int(riga[0]))
                if intestazione:
                    colonne[int(riga[0])] = dict(zip(intestazione, riga, strict=False))
        archi = next(f for f in file_nomi if f.endswith("edges.csv"))
        for riga in csv.reader(io.StringIO(archivio.read(archi).decode("utf-8"))):
            if riga and not riga[0].lstrip().startswith("#"):   # la prima riga è l'intestazione
                g.add_edge(int(riga[0]), int(riga[1]))

    # Le metriche sono pensate per reti semplici: niente collegamenti di un nodo con se stesso
    g.remove_edges_from(list(nx.selfloop_edges(g)))
    return g, colonne


def trova_o_crea(db, modello, nome: str, **altri):
    oggetto = db.scalar(select(modello).where(modello.nome == nome))
    if oggetto is None:
        oggetto = modello(nome=nome, **altri)
        db.add(oggetto)
        db.flush()
    return oggetto


def importa(voce: dict, db) -> None:
    dominio = db.scalar(select(DominioDB).where(DominioDB.nome == voce["dominio"]))
    if dominio is None:
        raise ValueError(f"Il dominio '{voce['dominio']}' non esiste: aggiungilo in db/seed.sql")

    rete = trova_o_crea(
        db, ReteDB, voce["nome"],
        titolo=voce["titolo"], descrizione=voce["descrizione"],
        fonte_url=URL_PAGINA.format(nome=voce["nome"]), dominio_id=dominio.id,
    )
    rete.titolo, rete.descrizione, rete.dominio_id = voce["titolo"], voce["descrizione"], dominio.id
    rete.fonte_url = URL_PAGINA.format(nome=voce["nome"])
    rete.tag = [trova_o_crea(db, TagDB, t) for t in voce["tag"]]
    info = NODI.get(voce["nome"], {})
    rete.cosa_nodi, rete.cosa_collegamenti = info.get("nodi"), info.get("collegamenti")

    try:
        g, colonne = scarica_grafo(voce["nome"], voce["versione"])
        titolo_gruppo = nomi_e_gruppi(g, colonne, info)   # scrive "nome" e "gruppo" su ogni nodo
        metriche = calcola_metriche(g)
        disegno = calcola_disegno(g)   # None se la rete è troppo grande da disegnare
        if disegno and titolo_gruppo and "gruppi" in disegno:
            disegno["titolo_gruppo"] = titolo_gruppo
    except Exception as errore:  # noqa: BLE001 - qualsiasi errore su una rete: la segno e passo alla prossima
        rete.stato = "errore"
        db.commit()
        print(f"  ERRORE: {errore}")
        return

    for colonna, valore in metriche.items():
        setattr(rete, colonna, valore)
    rete.disegno = disegno
    definizioni = DEFINIZIONI.get(voce["nome"], {})
    rete.hub = [{**h, "definizione": definizioni[h["nome"]]} if h["nome"] in definizioni else h
                for h in trova_hub(g)]
    storia = STORIE.get(voce["nome"], {})
    rete.storia = storia.get("storia")
    rete.storia_fonti = "\n".join(storia.get("fonti", [])) or None
    rete.spiegazione = genera_spiegazione(
        metriche, bipartita=voce.get("bipartita", False), dominio=voce["dominio"])
    rete.stato = "importata"
    rete.importata_il = datetime.now(UTC)
    db.commit()
    print(f"  ok: {metriche['n_nodi']} nodi, {metriche['n_archi']} collegamenti, "
          f"clustering {metriche['clustering']}, {metriche['n_comunita']} comunità, "
          f"{'disegno ok' if disegno else 'troppo grande da disegnare'}")


def main() -> None:
    with SessionLocal() as db:
        for i, voce in enumerate(RETI, start=1):
            print(f"[{i}/{len(RETI)}] {voce['titolo']} ({voce['nome']})")
            importa(voce, db)
    print("Fatto.")


if __name__ == "__main__":
    main()
