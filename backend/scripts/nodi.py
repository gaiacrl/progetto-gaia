# Cosa sono i nodi e i collegamenti di ogni rete del catalogo, e come leggere i loro nomi e gruppi.
#
# Per ogni rete:
#   "nodi", "collegamenti": le frasi mostrate nella pagina della rete;
#   "nome":   da quale colonna di nodes.csv (il file di Netzschleuder) prendere il nome di ogni nodo.
#             "etichetta" lo completa quando il nome è solo un numero (es. "membro {}" -> "membro 7");
#             "da_indice": True usa il numero del nodo quando i dati non hanno nomi;
#             "speciali": nomi da scrivere a mano per alcuni nodi.
#   "tipo":   nelle reti con due tipi di nodo (bipartite), la colonna che dice il tipo di ogni nodo;
#   "gruppo": una colonna con un gruppo VERO del nodo, che viene dai dati e non dal calcolo
#             (es. lo schieramento di un libro). "valori" traduce i codici in parole;
#             i valori che mancano nella traduzione restano come sono, "" e "-1" vuol dire nessun gruppo.
#
# Le colonne disponibili per ogni rete si vedono con:  python -m scripts.colonne_nodi

LEGHE_FOOTBALL = {
    "0": "Atlantic Coast", "1": "Big East", "2": "Big Ten", "3": "Big Twelve", "4": "Conference USA",
    "5": "indipendenti", "6": "Mid-American", "7": "Mountain West", "8": "Pacific Ten",
    "9": "Southeastern", "10": "Sun Belt", "11": "Western Athletic",
}

TIPI_MALATTIA = {
    "Bone": "malattie delle ossa", "Cancer": "tumori", "Cardiovascular": "malattie cardiovascolari",
    "Connective tissue disorder": "malattie del tessuto connettivo", "Dermatological": "malattie della pelle",
    "Developmental": "malattie dello sviluppo", "Ear,Nose,Throat": "orecchio, naso e gola",
    "Endocrine": "malattie endocrine", "Gastrointestinal": "malattie gastrointestinali",
    "Hematological": "malattie del sangue", "Immunological": "malattie immunitarie",
    "Metabolic": "malattie metaboliche", "Multiple": "più apparati", "Muscular": "malattie muscolari",
    "Neurological": "malattie neurologiche", "Nutritional": "malattie nutrizionali",
    "Ophthamological": "malattie degli occhi", "Psychiatric": "malattie psichiatriche",
    "Renal": "malattie dei reni", "Respiratory": "malattie respiratorie", "Skeletal": "malattie dello scheletro",
    "Unclassified": "non classificate",
}

SENZA_DIREZIONE = " Nei dati originali il collegamento ha una direzione; qui la ignoriamo."

NODI = {
    "diseasome": {
        "nodi": "Malattie genetiche e geni umani: due tipi di nodo diversi (rete bipartita).",
        "collegamenti": "Una malattia e un gene sono collegati se mutazioni di quel gene sono associate alla "
                        "malattia. Non ci sono collegamenti tra due malattie o tra due geni.",
        "nome": {"colonna": "name"},
        "tipo": {"colonna": "is_disorder", "valori": {"1": "malattia", "0": "gene"}},
        "gruppo": {"colonna": "disorder_class", "titolo": "Tipo di malattia", "valori": TIPI_MALATTIA},
    },
    "collins_yeast": {
        "nodi": "Proteine del lievito di birra.",
        "collegamenti": "Le due proteine fanno parte dello stesso complesso: lavorano legate insieme nella cellula.",
        "nome": {"da_indice": True, "etichetta": "proteina {}"},
    },
    "budapest_connectome": {
        "nodi": "Piccole zone del cervello umano, nella corteccia e sotto la corteccia.",
        "collegamenti": "Un fascio di fibre nervose unisce le due zone.",
        "nome": {"da_indice": True, "etichetta": "zona {}"},
    },
    "celegansneural": {
        "nodi": "Neuroni del verme C. elegans.",
        "collegamenti": "C'è una connessione nervosa (sinapsi o giunzione) tra i due neuroni." + SENZA_DIREZIONE,
        "nome": {"colonna": "label", "etichetta": "neurone {}"},
    },
    "netscience": {
        "nodi": "Scienziati che studiano le reti.",
        "collegamenti": "I due scienziati hanno firmato almeno un articolo insieme. Un articolo con tre autori "
                        "crea tre collegamenti, cioè un triangolo.",
        "nome": {"colonna": "label"},
    },
    "jazz_collab": {
        "nodi": "Gruppi jazz.",
        "collegamenti": "Almeno un musicista ha suonato in tutti e due i gruppi.",
        "nome": {"colonna": "name", "etichetta": "gruppo {}"},
    },
    "karate": {
        "nodi": "I membri del club di karate.",
        "collegamenti": "I due membri si frequentavano anche fuori dal club.",
        "nome": {"colonna": "name", "etichetta": "membro {}",
                 "speciali": {"1": "membro 1, l'istruttore (Mr. Hi)", "34": "membro 34, l'amministratore (John A.)"}},
        "gruppo": {"colonna": "groups", "titolo": "Dopo la divisione",
                   "valori": {"1": "con l'istruttore", "2": "con l'amministratore"}},
    },
    "dolphins": {
        "nodi": "Delfini, ognuno con il nome dato dai ricercatori.",
        "collegamenti": "I due delfini venivano visti insieme più spesso di quanto succederebbe per caso.",
        "nome": {"colonna": "label"},
    },
    "lesmis": {
        "nodi": "I personaggi dei Miserabili di Victor Hugo.",
        "collegamenti": "I due personaggi compaiono insieme in almeno un capitolo.",
        "nome": {"colonna": "label"},
    },
    "football": {
        "nodi": "Squadre di football americano universitario.",
        "collegamenti": "Le due squadre hanno giocato una contro l'altra nella stagione 2000.",
        "nome": {"colonna": "label"},
        "gruppo": {"colonna": "value", "titolo": "Lega", "valori": LEGHE_FOOTBALL},
    },
    "ecoli_transcription": {
        "nodi": "Operoni di E. coli: gruppi di geni vicini che vengono letti insieme.",
        "collegamenti": "Uno dei due operoni produce un fattore di trascrizione che regola l'altro." + SENZA_DIREZIONE,
        "nome": {"colonna": "name", "etichetta": "operone {}"},
    },
    "yeast_transcription": {
        "nodi": "Geni del lievito di birra.",
        "collegamenti": "Uno dei due geni produce un fattore di trascrizione che regola l'altro." + SENZA_DIREZIONE,
        "nome": {"colonna": "name", "etichetta": "gene {}"},
    },
    "celegans_metabolic": {
        "nodi": "Molecole del metabolismo (metaboliti) del verme C. elegans. I dati non dicono quali sono.",
        "collegamenti": "Le due molecole partecipano alla stessa reazione chimica.",
        "nome": {"da_indice": True, "etichetta": "molecola {}"},
    },
    "interactome_vidal": {
        "nodi": "Proteine umane, indicate con il nome del gene che le produce.",
        "collegamenti": "Le due proteine si legano tra loro in laboratorio (saggio a due ibridi in lievito).",
        "nome": {"colonna": "name"},
    },
    "reactome": {
        "nodi": "Proteine umane.",
        "collegamenti": "Le due proteine partecipano alla stessa reazione o fanno parte dello stesso complesso.",
        "nome": {"da_indice": True, "etichetta": "proteina {}"},
    },
    "malaria_genes": {
        "nodi": "Geni var del parassita della malaria.",
        "collegamenti": "I due geni condividono un tratto di sequenza nella regione variabile numero 6: "
                        "segno che si sono scambiati dei pezzi.",
        "nome": {"colonna": "name", "etichetta": "gene var {}"},
        "gruppo": {"colonna": "UPS", "titolo": "Gruppo UPS (tipo di promotore)",
                   "valori": {"1": "UPS 1", "2": "UPS 2", "3": "UPS 3"}},
    },
    "messal_shale": {
        "nodi": "Organismi fossili (piante, animali, funghi, batteri) e risorse non viventi come i detriti.",
        "collegamenti": "Uno dei due si nutre dell'altro." + SENZA_DIREZIONE,
        "nome": {"colonna": "name"},
        "gruppo": {"colonna": "group", "titolo": "Gruppo"},
    },
    "foodweb_little_rock": {
        "nodi": "Specie o generi del lago, più la materia organica.",
        "collegamenti": "Uno dei due si nutre dell'altro." + SENZA_DIREZIONE,
        "nome": {"colonna": "name"},
        "gruppo": {"colonna": "group", "titolo": "Gruppo"},
    },
    "polbooks": {
        "nodi": "Libri sulla politica degli Stati Uniti.",
        "collegamenti": "I due libri venivano comprati spesso dalle stesse persone su Amazon.",
        "nome": {"colonna": "label"},
        "gruppo": {"colonna": "value", "titolo": "Schieramento",
                   "valori": {"l": "progressista", "c": "conservatore", "n": "neutrale"}},
    },
    "power": {
        "nodi": "Centrali, trasformatori e stazioni elettriche.",
        "collegamenti": "Una linea ad alta tensione unisce i due punti.",
        "nome": {"da_indice": True, "etichetta": "stazione {}"},
    },
}


def nomi_e_gruppi(g, colonne: dict, config: dict) -> str | None:
    """Scrive sul grafo gli attributi "nome" e "gruppo" di ogni nodo.

    colonne: per ogni nodo (il suo numero), le sue colonne di nodes.csv, es. {"label": "Myriel"}.
    Restituisce il titolo dei gruppi (es. "Schieramento"), o None se la rete non ha gruppi.
    """
    nome = config.get("nome")
    gruppo = config.get("gruppo")
    tipo = config.get("tipo")
    for nodo in g.nodes():
        dati = colonne.get(nodo, {})
        if nome:
            valore = str(nodo + 1) if nome.get("da_indice") else dati.get(nome["colonna"], "").strip()
            vero = True   # il nome viene dai dati così com'è (si può cercare su Wikipedia)
            if valore in nome.get("speciali", {}):
                valore, vero = nome["speciali"][valore], False
            elif nome.get("etichetta") and (valore.isdigit() or nome.get("da_indice")):
                valore, vero = nome["etichetta"].format(valore), False
            if valore:
                g.nodes[nodo]["nome"] = valore
                g.nodes[nodo]["nome_vero"] = vero
        if tipo:
            valore = dati.get(tipo["colonna"], "").strip()
            g.nodes[nodo]["tipo"] = tipo["valori"].get(valore, valore)
        if gruppo:
            valore = dati.get(gruppo["colonna"], "").strip()
            valore = gruppo.get("valori", {}).get(valore, valore)
            if valore and valore != "-1":
                g.nodes[nodo]["gruppo"] = valore
    return gruppo["titolo"] if gruppo else None
