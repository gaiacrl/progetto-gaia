# Le definizioni degli hub delle reti del catalogo, scritte per NetReader con parole nostre
# (niente testo copiato da libri o siti). Lo script di importazione le aggiunge agli hub che hanno
# esattamente questo nome. Per vedere i nomi degli hub di ogni rete:
#   psql -d catalogo_reti -At -c "SELECT r.nome, h->>'nome' FROM reti r, jsonb_array_elements(r.hub) h"
#
# Non ci sono definizioni per le reti con nomi solo numerici (neuroni, operoni, molecole…), né per persone,
# squadre e libri. Per i geni del lievito i nomi nei dati originali non sono documentati e in parte non
# corrispondono ai regolatori noti: meglio nessuna definizione che una sbagliata.

CHIRONOMIDE = ("Un genere di chironomidi: moscerini simili a zanzare, ma che non pungono. Le larve vivono sul "
               "fondo del lago e sono il cibo di moltissimi pesci e insetti: per questo hanno tanti collegamenti.")

DEFINIZIONI = {
    "diseasome": {
        "Deafness": "Sordità: perdita parziale o totale dell'udito. Ne esistono molte forme ereditarie, "
                    "causate da mutazioni in decine di geni diversi: per questo è l'hub della rete.",
        "Leukemia": "Leucemia: tumore delle cellule del sangue che nascono nel midollo osseo. Le cellule "
                    "malate si moltiplicano senza controllo e prendono il posto di quelle sane.",
        "Colon cancer": "Tumore del colon, la parte principale dell'intestino crasso. Alcune forme sono "
                        "ereditarie, come la sindrome di Lynch e la poliposi adenomatosa familiare.",
        "Retinitis pigmentosa": "Retinite pigmentosa: gruppo di malattie ereditarie della retina. I fotorecettori "
                                "muoiono piano piano: prima si perde la vista di notte e ai lati, poi al centro.",
        "Diabetes mellitus": "Diabete mellito: lo zucchero (glucosio) nel sangue resta troppo alto, perché "
                             "l'insulina manca (tipo 1) o funziona male (tipo 2).",
        "Cardiomyopathy": "Cardiomiopatia: malattie del muscolo del cuore, che diventa troppo spesso, "
                          "dilatato o rigido e pompa il sangue peggio.",
        "Mental retardation": "È il termine usato nei dati originali (2007). Oggi si dice disabilità "
                              "intellettiva: difficoltà nel ragionamento e nell'apprendimento che iniziano "
                              "durante lo sviluppo.",
        "Blood group": "Non è una malattia: sono i gruppi sanguigni (come AB0 e Rh), cioè le molecole sulla "
                       "superficie dei globuli rossi. Sono nella rete perché il database di partenza raccoglie "
                       "tutti i caratteri ereditari, non solo le malattie.",
        "Obesity": "Obesità: eccesso di grasso nel corpo, tanto da danneggiare la salute. Dipende da molti "
                   "geni insieme e dall'ambiente (alimentazione, movimento).",
        "Breast cancer": "Tumore della mammella. Una piccola parte dei casi è ereditaria, legata soprattutto a "
                         "mutazioni dei geni BRCA1 e BRCA2.",
    },
    "interactome_vidal": {
        "DIPA": "Proteina del nucleo che aiuta a regolare quali geni vengono letti. Il nome viene dal fatto che "
                "si lega a una proteina del virus dell'epatite delta. Attenzione: negli esperimenti a due "
                "ibridi alcune proteine «appiccicose» risultano legate a moltissime altre, e non tutti quei "
                "legami avvengono davvero nella cellula.",
        "MDFI": "Proteina che frena i fattori della famiglia MyoD, quelli che fanno diventare muscolo una "
                "cellula. Serve a controllare quando e dove si forma il muscolo.",
        "EWSR1": "Proteina che lega l'RNA. Nel sarcoma di Ewing, un tumore delle ossa dei giovani, il suo gene "
                 "si spezza e si fonde con un altro gene (di solito FLI1): la proteina «ibrida» che ne esce "
                 "fa crescere il tumore.",
        "KRTAP4-12": "Proteina associata alla cheratina: insieme alle cheratine forma la struttura dei capelli "
                     "e dei peli.",
        "TRAF2": "Proteina che trasmette i segnali dei recettori del TNF, una molecola dell'infiammazione. "
                 "Aiuta ad accendere NF-κB, un interruttore che decide se la cellula si infiamma o sopravvive.",
        "PLSCR1": "Fosfolipide scramblasi 1: sposta i fosfolipidi da uno strato all'altro della membrana "
                  "della cellula. Viene prodotta di più durante le infezioni virali e ha anche un ruolo antivirale.",
        "MAGEA11": "Proteina che di solito si trova solo nel testicolo, ma che compare anche in alcuni tumori. "
                   "Aiuta il recettore degli androgeni (gli ormoni maschili) ad accendere i suoi geni.",
        "KRT15": "Cheratina 15: una delle proteine che formano lo «scheletro» delle cellule della pelle. Si "
                 "trova soprattutto nello strato più profondo e nelle cellule staminali del follicolo del pelo.",
        "FXR2": "Proteina che lega l'RNA e regola la produzione di altre proteine nei neuroni. È una «parente» "
                "di FMRP, la proteina che manca nella sindrome dell'X fragile.",
        "NDP52": "Recettore dell'autofagia: riconosce i batteri entrati nella cellula (per esempio la "
                 "Salmonella) e li fa chiudere in una membrana per distruggerli.",
    },
    "lesmis": {
        "Valjean": "Il protagonista: ex galeotto condannato per aver rubato del pane, cambia vita, diventa "
                   "sindaco sotto falso nome e cresce Cosette come una figlia.",
        "Gavroche": "Ragazzino di strada di Parigi, figlio abbandonato dei Thénardier. Muore sulla barricata "
                    "mentre raccoglie cartucce.",
        "Marius": "Giovane studente che si innamora di Cosette. Combatte sulla barricata e viene salvato da Valjean.",
        "Javert": "Ispettore di polizia che insegue Valjean per tutto il romanzo, convinto che la legge non "
                  "ammetta eccezioni.",
        "Thenardier": "Locandiere disonesto che sfrutta Cosette da bambina e poi diventa un criminale a Parigi.",
        "Fantine": "Giovane operaia, madre di Cosette. Perde il lavoro e cade nella miseria per mantenere la figlia.",
        "Enjolras": "Il capo degli studenti rivoluzionari (gli «Amici dell'ABC») sulla barricata del 1832.",
        "Courfeyrac": "Uno degli Amici dell'ABC, amico di Marius: è lui a portarlo nel gruppo.",
        "Bossuet": "Uno degli Amici dell'ABC, famoso per la sua sfortuna.",
        "Bahorel": "Uno degli Amici dell'ABC, studente vivace e attaccabrighe.",
    },
    "foodweb_little_rock": {
        "Campeloma decisum": "Una lumaca d'acqua dolce che vive sul fondo dei laghi e dei fiumi e si nutre di "
                             "detriti e alghe.",
        "Amphipoda Crangonyx gracilis": "Un piccolo crostaceo anfipode d'acqua dolce, lungo pochi millimetri. "
                                        "Mangia detriti e alghe ed è preda di pesci e insetti.",
        "Stenochironomus": CHIRONOMIDE,
        "Polypedilum": CHIRONOMIDE,
        "Pseudochironomus": CHIRONOMIDE,
        "Glyptotendipes": CHIRONOMIDE,
        "Microtendipes": CHIRONOMIDE,
        "Sphaeriidae": "Piccoli molluschi bivalvi d'acqua dolce, grandi come un'unghia. Filtrano l'acqua per "
                       "nutrirsi.",
        "Annelida Oligochaete": "Vermi oligocheti, parenti del lombrico. Vivono nel fango del fondo e mangiano "
                                "detriti.",
        "Turbellaria Tricladida": "Planarie: vermi piatti predatori, famosi perché da un pezzo del corpo "
                                  "possono ricostruire l'animale intero.",
    },
    "messal_shale": {
        "Pseudasturidae (Serudaptus pohli)": "Un uccello estinto, di una famiglia vicina ai pappagalli e ai "
                                             "passeriformi. Nella ricostruzione ha moltissimi collegamenti, tra "
                                             "prede e predatori: per questo è l'hub della rete.",
        "Formicidae (Formicium simillimum)": "Una formica estinta di Messel, dello stesso genere di "
                                             "Formicium giganteum, una delle formiche più grandi mai esistite.",
        "Fam. indet. (Pumiliornis tessellatus)": "Un uccellino estinto di cui non si conosce la famiglia "
                                                 "(«fam. indet.»). In un esemplare è stato trovato polline nello "
                                                 "stomaco: è una delle prove più antiche di uccelli che si nutrono "
                                                 "del nettare dei fiori.",
        "Tettigoniidae": "Cavallette dalle antenne lunghe. Mangiano foglie e piccoli insetti e sono a loro volta "
                         "prede di molti animali.",
        "Asilidae (gen. et sp. indet.)": "Mosche predatrici (asilidi) che catturano altri insetti in volo. "
                                         "Genere e specie non sono stati identificati.",
        "Reduviidae (Amphibolus disponsi)": "Una cimice predatrice: punge altri insetti con il rostro e ne "
                                            "succhia il contenuto.",
        "Mantispidae (Symphrasites eocenicus)": "Un mantispide: insetto con le zampe anteriori da predatore, "
                                                "simili a quelle della mantide religiosa.",
        "Formicidae (Formicium giganteum)": "Una delle formiche più grandi mai esistite: le regine arrivavano "
                                            "a circa 15 cm di apertura alare.",
        "Carabidae (?Harpalus sp.)": "Un coleottero carabide. Il punto di domanda vuol dire che "
                                     "l'attribuzione al genere Harpalus è incerta.",
        "Apodidae (Scaniacypselus szarskii)": "Un rondone primitivo: come i rondoni di oggi, cacciava insetti "
                                              "in volo.",
    },
}
