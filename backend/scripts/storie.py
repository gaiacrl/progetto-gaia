# Le storie delle reti del catalogo: da dove vengono i dati e cosa hanno scoperto gli studi originali.
# Ogni storia ha le sue fonti; lo script di importazione le salva nel database insieme alla rete.
# Le fonti sono separate da un a capo (\n) quando si salvano.

STORIE = {
    "karate": {
        "storia": (
            "Tra il 1970 e il 1972 l'antropologo Wayne Zachary osservò un club di karate universitario. "
            "Durante lo studio nacque un conflitto tra l'istruttore («Mr. Hi») e l'amministratore del club "
            "(«John A.»), e il club si divise in due: circa metà dei membri fondò un nuovo club con l'istruttore. "
            "Usando solo la rete delle amicizie, Zachary riuscì a prevedere da che parte sarebbe andato ogni "
            "membro, sbagliandone uno solo.\n\n"
            "Dal 2002, quando Girvan e Newman la usarono per provare il loro metodo per trovare le comunità, è "
            "diventata la rete di prova più usata. Tra chi studia le reti esiste perfino lo «Zachary Karate Club "
            "Club»: un trofeo che passa a chi, in un convegno, usa per primo questa rete come esempio."
        ),
        "fonti": [
            ("W. W. Zachary, «An information flow model for conflict and fission in small groups», "
            "Journal of Anthropological Research 33(4), 452–473 (1977)."),
            ("M. Girvan e M. E. J. Newman, «Community structure in social and biological networks», "
            "PNAS 99, 7821–7826 (2002)."),
            "Voce «Zachary's karate club», Wikipedia in inglese (per lo Zachary Karate Club Club).",
        ],
    },
    "dolphins": {
        "storia": (
            "I dati vengono da un gruppo di circa 60 tursiopi che vive a Doubtful Sound, un fiordo nel sud della "
            "Nuova Zelanda, seguito per anni dai ricercatori dell'Università di Otago. È una popolazione piccola e "
            "chiusa: per anni non si sono visti delfini andarsene o arrivarne di nuovi, una stabilità mai "
            "osservata prima in questa specie.\n\n"
            "Lusseau e Newman ci hanno applicato i metodi nati per le reti sociali umane: la rete dei delfini "
            "somiglia alle nostre per alcuni aspetti, ma è diversa in altri, per esempio in come si legano tra "
            "loro i delfini con molti o pochi contatti."
        ),
        "fonti": [
            ("D. Lusseau e altri, «The bottlenose dolphin community of Doubtful Sound features a large "
            "proportion of long-lasting associations», Behavioral Ecology and Sociobiology 54 (2003)."),
            ("D. Lusseau e M. E. J. Newman, «Identifying the role that individual animals play in their social "
            "network», Proceedings of the Royal Society B (2004)."),
        ],
    },
    "lesmis": {
        "storia": (
            "Le coppie di personaggi che compaiono nello stesso capitolo del romanzo di Victor Hugo sono state "
            "raccolte dall'informatico Donald Knuth nel libro The Stanford GraphBase (1993), una raccolta di dati "
            "per esercitarsi con gli algoritmi sui grafi. La rete è stata poi preparata da Mark Newman ed è "
            "diventata un classico per provare i metodi che cercano le comunità.\n\n"
            "Nel disegno si riconosce subito il protagonista, Jean Valjean: è il nodo con più collegamenti e "
            "tiene insieme gran parte dei gruppi di personaggi."
        ),
        "fonti": [
            ("D. E. Knuth, «The Stanford GraphBase: A Platform for Combinatorial Computing», "
            "Addison-Wesley (1993)."),
        ],
    },
    "football": {
        "storia": (
            "Sono le partite della stagione 2000 tra le squadre universitarie della prima divisione di football "
            "americano (Division I-A). Le squadre sono divise in leghe, le «conference», e giocano soprattutto "
            "con le squadre della propria lega. Girvan e Newman la usarono nel 2002 come prova: il loro metodo, "
            "senza sapere niente delle leghe, le ritrovò quasi tutte.\n\n"
            "Un dettaglio scoperto anni dopo da Tim Evans: nel file originale le leghe assegnate alle squadre "
            "sono quelle del 2001 e non del 2000, quindi le poche squadre che hanno cambiato lega tra le due "
            "stagioni risultano nella lega sbagliata."
        ),
        "fonti": [
            ("M. Girvan e M. E. J. Newman, «Community structure in social and biological networks», "
            "PNAS 99, 7821–7826 (2002)."),
            "T. S. Evans, Journal of Statistical Mechanics, P12037 (2010).",
        ],
    },
    "netscience": {
        "storia": (
            "Mark Newman l'ha costruita nel 2006 partendo dalle bibliografie di due grandi articoli di rassegna "
            "sulle reti, il suo del 2003 e quello di Boccaletti e colleghi del 2006, con qualche articolo aggiunto "
            "a mano. È quindi la rete delle persone che studiano le reti.\n\n"
            "Nell'articolo originale Newman analizzò solo il pezzo più grande, con 379 scienziati. Questa versione "
            "contiene tutti i 1589 nomi, ed è per questo che è spezzata in tanti pezzi: sono i gruppi che non "
            "hanno mai scritto con nessuno del pezzo principale."
        ),
        "fonti": [
            ("M. E. J. Newman, «Finding community structure in networks using the eigenvectors of matrices», "
            "Physical Review E 74, 036104 (2006)."),
            "M. E. J. Newman, «The structure and function of complex networks», SIAM Review 45, 167–256 (2003).",
            ("S. Boccaletti e altri, «Complex networks: structure and dynamics», Physics Reports 424, "
            "175–308 (2006)."),
        ],
    },
    "jazz_collab": {
        "storia": (
            "I dati vengono dal Red Hot Jazz Archive, un archivio di registrazioni jazz dal 1912 al 1940. Gleiser "
            "e Danon costruirono la rete a due livelli: tra musicisti e, come qui, tra gruppi, collegati se hanno "
            "avuto almeno un musicista in comune.\n\n"
            "Le comunità che trovarono corrispondono alle città dove i gruppi registravano e alla separazione tra "
            "musicisti bianchi e neri di quegli anni, due cose ben documentate nella storia del jazz."
        ),
        "fonti": [
            ("P. M. Gleiser e L. Danon, «Community structure in jazz», Advances in Complex Systems 6(4), "
            "565–573 (2003)."),
        ],
    },
    "celegansneural": {
        "storia": (
            "Il verme C. elegans è lungo circa un millimetro e ha 302 neuroni. Nel 1986 John White e colleghi "
            "pubblicarono la mappa completa delle connessioni del suo sistema nervoso, ricostruita da fotografie "
            "al microscopio elettronico di fettine sottilissime del verme. Era la prima volta per un animale: "
            "l'articolo, lungo 340 pagine e soprannominato «The mind of a worm», è considerato l'inizio della "
            "connettomica.\n\n"
            "Nel 1998 Watts e Strogatz usarono questa rete nel loro famoso articolo sui «mondi piccoli». La "
            "versione nel catalogo è la loro, con 297 neuroni."
        ),
        "fonti": [
            ("J. G. White, E. Southgate, J. N. Thomson e S. Brenner, «The structure of the nervous system of the "
            "nematode Caenorhabditis elegans», Philosophical Transactions of the Royal Society B 314, "
            "1–340 (1986)."),
            ("D. J. Watts e S. H. Strogatz, «Collective dynamics of 'small-world' networks», Nature 393, "
            "440–442 (1998)."),
        ],
    },
    "diseasome": {
        "storia": (
            "Goh, Barabási e colleghi presero dal catalogo OMIM (Online Mendelian Inheritance in Man) le "
            "associazioni note tra malattie genetiche e geni, e le misero in un'unica rete con due tipi di nodi: "
            "le malattie e i geni.\n\n"
            "Videro che i geni legati a malattie simili tendono a produrre proteine che interagiscono tra loro, e "
            "che la maggior parte dei geni delle malattie non sono geni essenziali né molto collegati: stanno ai "
            "margini della rete delle funzioni della cellula."
        ),
        "fonti": [
            ("K.-I. Goh, M. E. Cusick, D. Valle, B. Childs, M. Vidal e A.-L. Barabási, «The human disease "
            "network», PNAS 104(21), 8685–8690 (2007)."),
        ],
    },
    "collins_yeast": {
        "storia": (
            "Collins e colleghi rianalizzarono insieme due grandi esperimenti del 2006, di Gavin e di Krogan, che "
            "avevano cercato quali proteine del lievito di birra si legano tra loro. Combinando i due, "
            "ottennero una mappa delle interazioni molto più affidabile.\n\n"
            "Il lievito è uno degli organismi più studiati in biologia: per questo le sue reti di proteine sono "
            "tra le prime a essere state mappate."
        ),
        "fonti": [
            ("S. R. Collins e altri, «Toward a comprehensive atlas of the physical interactome of Saccharomyces "
            "cerevisiae», Molecular & Cellular Proteomics 6(3), 439–450 (2007)."),
        ],
    },
    "budapest_connectome": {
        "storia": (
            "È il Budapest Reference Connectome, preparato da un gruppo dell'Università Eötvös di Budapest a "
            "partire dalle risonanze magnetiche dello Human Connectome Project. Ogni nodo è una delle 1015 aree "
            "della materia grigia; due aree sono collegate se tra loro passa un fascio di fibre nervose.\n\n"
            "È una rete «di consenso»: tiene solo i collegamenti presenti in molte delle persone esaminate, così "
            "rappresenta un cervello adulto sano «medio» invece di quello di una persona sola."
        ),
        "fonti": [
            ("B. Szalkai, C. Kerepesi, B. Varga e V. Grolmusz, «Parameterizable consensus connectomes from the "
            "Human Connectome Project: the Budapest Reference Connectome Server v3.0», Cognitive Neurodynamics "
            "(2017)."),
        ],
    },

    "ecoli_transcription": {
        "storia": (
            "Nel 2002 Shai Shen-Orr, Ron Milo, Shmoolik Mangan e Uri Alon raccolsero quali geni di E. coli "
            "regolano quali altri, soprattutto dal database RegulonDB. Poi si chiesero: ci sono piccoli schemi "
            "di collegamento che compaiono molto più spesso che in una rete mescolata a caso? La risposta fu sì, "
            "e li chiamarono «motivi».\n\n"
            "Il più famoso è il «feed-forward loop»: un regolatore X accende un gene Z sia direttamente sia "
            "passando da un secondo regolatore Y. Studi successivi hanno mostrato che questo schema funziona "
            "come un filtro: il gene Z si accende solo se il segnale dura abbastanza, e ignora i segnali brevi "
            "e casuali. È uno dei primi esempi in cui la forma di una piccola rete spiega cosa fa la cellula."
        ),
        "fonti": [
            ("S. S. Shen-Orr, R. Milo, S. Mangan e U. Alon, «Network motifs in the transcriptional regulation "
             "network of Escherichia coli», Nature Genetics 31, 64–68 (2002)."),
            ("S. Mangan e U. Alon, «Structure and function of the feed-forward loop network motif», "
             "PNAS 100, 11980–11985 (2003)."),
        ],
    },
    "yeast_transcription": {
        "storia": (
            "Questa rete viene dallo stesso gruppo di ricerca di quella di E. coli. Nel 2002 Ron Milo e "
            "colleghi cercarono i «motivi» (piccoli schemi di collegamento più frequenti del caso) in reti "
            "molto diverse: regolazione dei geni nel lievito e in E. coli, neuroni del verme C. elegans, "
            "reti alimentari, circuiti elettronici e pagine web.\n\n"
            "Scoprirono che ogni famiglia di reti ha i suoi motivi tipici: il «feed-forward loop» compare "
            "sia nella regolazione dei geni sia nei neuroni, mentre nelle reti alimentari prevalgono altri "
            "schemi, come le catene di tre specie. È un'idea utile anche qui: reti con lo stesso compito "
            "tendono ad avere la stessa forma."
        ),
        "fonti": [
            ("R. Milo, S. Shen-Orr, S. Itzkovitz, N. Kashtan, D. Chklovskii e U. Alon, «Network motifs: "
             "simple building blocks of complex networks», Science 298, 824–827 (2002)."),
        ],
    },
    "celegans_metabolic": {
        "storia": (
            "Nel 2000 Hawoong Jeong, Albert-László Barabási e colleghi ricostruirono le reti metaboliche di "
            "43 organismi, dai batteri agli eucarioti. Trovarono che si somigliano molto: poche molecole "
            "(come l'ATP o l'acqua) partecipano a moltissime reazioni e fanno da hub, e la distanza tra due "
            "molecole resta di pochi passi anche negli organismi con un metabolismo più grande.\n\n"
            "Questa versione per il verme C. elegans è stata usata nel 2005 da Jordi Duch e Alex Arenas per "
            "provare un metodo per trovare le comunità. I nomi delle molecole non sono disponibili: i nodi "
            "sono solo numeri."
        ),
        "fonti": [
            ("H. Jeong, B. Tombor, R. Albert, Z. N. Oltvai e A.-L. Barabási, «The large-scale organization "
             "of metabolic networks», Nature 407, 651–654 (2000)."),
            ("J. Duch e A. Arenas, «Community detection in complex networks using extremal optimization», "
             "Physical Review E 72, 027104 (2005)."),
        ],
    },
    "interactome_vidal": {
        "storia": (
            "Nel 2005 il gruppo di Marc Vidal pubblicò una delle prime mappe su larga scala delle proteine "
            "umane che si legano tra loro. Usarono il saggio a due ibridi in lievito: si mettono due proteine "
            "umane dentro una cellula di lievito, e se si legano il lievito accende un gene che si vede. "
            "Ne uscirono circa 2.800 interazioni tra circa 1.500 proteine, molte mai osservate prima.\n\n"
            "Nelle reti di proteine si trovano spesso degli hub. Già nel 2001, nel lievito, Jeong e colleghi "
            "avevano notato che togliere una proteina hub uccide la cellula molto più spesso che toglierne "
            "una poco collegata."
        ),
        "fonti": [
            ("J.-F. Rual et al., «Towards a proteome-scale map of the human protein–protein interaction "
             "network», Nature 437, 1173–1178 (2005)."),
            ("H. Jeong, S. P. Mason, A.-L. Barabási e Z. N. Oltvai, «Lethality and centrality in protein "
             "networks», Nature 411, 41–42 (2001)."),
        ],
    },
    "reactome": {
        "storia": (
            "Reactome è un database gratuito delle vie biologiche umane: metabolismo, segnali, ciclo cellulare "
            "e molto altro. Ogni reazione è inserita e controllata a mano da biologi, partendo dagli articoli "
            "scientifici. Questa rete è la versione del 2014.\n\n"
            "Qui due proteine sono collegate se lavorano nella stessa reazione o nello stesso complesso. Per "
            "questo la rete è piena di gruppi chiusi: tutte le proteine di un complesso sono collegate tra "
            "loro, e il clustering viene alto. È un buon esempio di come il modo di costruire i collegamenti "
            "cambia i numeri. È anche troppo grande per essere disegnata qui."
        ),
        "fonti": [
            ("G. Joshi-Tope et al., «Reactome: a knowledgebase of biological pathways», Nucleic Acids "
             "Research 33, D428–D432 (2005)."),
            "Dati di Reactome (reactome.org), con licenza CC BY 4.0.",
        ],
    },
    "malaria_genes": {
        "storia": (
            "Il parassita della malaria, Plasmodium falciparum, ha circa 60 geni var. Ognuno produce una "
            "proteina che il parassita espone sulla superficie dei globuli rossi infettati. Cambiando gene "
            "var, il parassita cambia «aspetto» e sfugge al sistema immunitario. Questi geni cambiano anche "
            "scambiandosi pezzi tra loro (ricombinazione).\n\n"
            "Nel 2013 Daniel Larremore, Aaron Clauset e Caroline Buckee trasformarono questi scambi in reti: "
            "una per ciascuna delle nove regioni più variabili dei geni. Hanno trovato che gli scambi non "
            "avvengono a caso ma dentro gruppi di geni, cioè comunità. Qui c'è la rete della regione numero 6."
        ),
        "fonti": [
            ("D. B. Larremore, A. Clauset e C. O. Buckee, «A network approach to analyzing highly recombinant "
             "malaria parasite genes», PLOS Computational Biology 9, e1003268 (2013)."),
        ],
    },
    "messal_shale": {
        "storia": (
            "Messel è una cava vicino a Darmstadt, in Germania, dove si trovano fossili conservati in modo "
            "eccezionale: un lago e la foresta intorno di circa 48 milioni di anni fa, nell'Eocene. A volte si "
            "vede perfino cosa c'era nello stomaco degli animali.\n\n"
            "Nel 2014 Jennifer Dunne, Conrad Labandeira e Richard Williams ricostruirono chi mangiava chi, "
            "usando i contenuti dello stomaco, gli escrementi fossili, i segni dei morsi sulle foglie, la forma "
            "dei denti e la dieta dei parenti di oggi. Ogni collegamento ha un grado di certezza. Hanno trovato "
            "che questa rete ha già la stessa forma delle reti alimentari moderne: circa 18 milioni di anni "
            "dopo l'estinzione dei dinosauri, gli ecosistemi si erano già riorganizzati come quelli di oggi."
        ),
        "fonti": [
            ("J. A. Dunne, C. C. Labandeira e R. J. Williams, «Highly resolved early Eocene food webs show "
             "development of modern trophic structure after the end-Cretaceous extinction», Proceedings of "
             "the Royal Society B 281, 20133280 (2014)."),
            ("R. J. Williams, E. L. Berlow, J. A. Dunne, A.-L. Barabási e N. D. Martinez, «Two degrees of "
             "separation in complex food webs», PNAS 99, 12913–12916 (2002)."),
        ],
    },
    "foodweb_little_rock": {
        "storia": (
            "Nel 1991 l'ecologo Neo Martinez costruì la rete alimentare del Little Rock Lake, in Wisconsin, "
            "con un dettaglio mai visto prima: quasi tutte le specie sono distinte una per una, invece di "
            "essere raggruppate in categorie come «pesci» o «alghe».\n\n"
            "Così mostrò che molte «regole» sulle reti alimentari trovate fino ad allora dipendevano da "
            "quanto grossolanamente erano state raggruppate le specie. Nei dati di questa versione c'è anche "
            "un nodo in più (il numero 0) che non corrisponde a una specie: fa da fonte comune per alghe e "
            "materia organica."
        ),
        "fonti": [
            ("N. D. Martinez, «Artifacts or attributes? Effects of resolution on the Little Rock Lake food "
             "web», Ecological Monographs 61, 367–392 (1991)."),
        ],
    },
    "polbooks": {
        "storia": (
            "Valdis Krebs raccolse questi dati da Amazon, usando la funzione «chi ha comprato questo libro "
            "ha comprato anche…», per i libri di politica americana usciti intorno alle elezioni del 2004. "
            "Mark Newman poi etichettò ogni libro come progressista, conservatore o neutrale, leggendo le "
            "descrizioni e le recensioni.\n\n"
            "Nel 2006 Newman la usò per provare il suo metodo per trovare le comunità: le comunità trovate "
            "solo dai collegamenti corrispondono quasi del tutto ai due schieramenti. Chi compra un libro di "
            "una parte raramente compra libri dell'altra."
        ),
        "fonti": [
            "V. Krebs, «The political books network», dati non pubblicati.",
            ("M. E. J. Newman, «Modularity and community structure in networks», PNAS 103, 8577–8582 "
             "(2006)."),
        ],
    },
    "power": {
        "storia": (
            "È una delle tre reti dell'articolo che nel 1998 rese famoso il «mondo piccolo». Duncan Watts e "
            "Steven Strogatz mostrarono che la rete elettrica degli Stati Uniti occidentali, come i neuroni "
            "di C. elegans e gli attori di Hollywood, ha molti più triangoli di una rete casuale (circa 16 "
            "volte tanti).\n\n"
            "Però è diversa dalle altre reti del catalogo: ogni stazione ha pochi collegamenti, non ci sono "
            "grandi hub, e per andare da un punto all'altro servono molti passi (circa 19). Una rete costruita "
            "sul territorio, con linee che costano e collegano soprattutto luoghi vicini, cresce così."
        ),
        "fonti": [
            ("D. J. Watts e S. H. Strogatz, «Collective dynamics of 'small-world' networks», Nature 393, "
             "440–442 (1998)."),
            ("L. A. N. Amaral, A. Scala, M. Barthélémy e H. E. Stanley, «Classes of small-world networks», "
             "PNAS 97, 11149–11152 (2000)."),
        ],
    },
}
