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
}
