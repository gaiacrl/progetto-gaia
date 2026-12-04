# NetReader • Catalogo di Reti (ﾉ◕ヮ◕)ﾉ*:･ﾟ✧

Un catalogo di reti reali (biologiche, ecologiche, sociali, cerebrali) in cui ogni metrica
è spiegata in parole semplici, per capire com'è fatta una rete anche senza essere esperti.
È pensato per chi studia: chi segue un primo corso di reti, o chi vuole vedere com'è
collegato quello che sta studiando.

Stack: PostgreSQL · FastAPI + SQLAlchemy · networkx · Next.js + React + Tailwind

L'idea, riquadro per riquadro (per chi, il problema, cosa offre), è in [CANVAS.md](CANVAS.md).

## Cosa si può fare

- **Sfogliare il catalogo** di 20 reti reali, filtrando per dominio e per tag.
- **Leggere la scheda di una rete**: le metriche con una spiegazione a parole, la sua
  storia (da dove viene e perché è famosa, con le fonti) e il **disegno** della rete,
  colorato per comunità.
- **Sapere cosa sono nodi e collegamenti** di ogni rete (per esempio: i nodi sono scienziati,
  un collegamento vuol dire "hanno firmato almeno un articolo insieme").
- **Cliccare su un nodo** del disegno per vedere chi è (il nome, quando i dati lo hanno), il suo gruppo,
  quanti collegamenti ha e chi sono i suoi vicini. Quando i dati hanno dei gruppi veri (lo schieramento
  dei libri, le leghe del football), per ogni comunità il sito dice quale gruppo prevale: così si vede se
  l'algoritmo ha ritrovato una divisione reale.
- **Vedere gli hub** di ogni rete: i 10 nodi più collegati, con il numero di collegamenti e quanto fanno
  da "ponte" tra parti diverse della rete.
- Nelle reti con **due tipi di nodo** (per esempio malattie e geni) un tipo è disegnato con i cerchi e
  l'altro con i quadrati.
- **Esplorare il disegno**: zoom con la rotella o con i bottoni, trascinamento, schermo intero.
  Passando sopra un nodo si vedono quanti collegamenti ha e i suoi triangoli (in verde)
  e le V aperte (tratteggiate), cioè da dove viene il clustering.
- **Vedere i tratti tipici del suo tipo**: per esempio le reti biologiche hanno di solito degli hub
  e assortatività negativa, quelle alimentari sono fitte e con distanze di due passi. Per ogni
  tratto il sito dice se questa rete lo ha o no, con i numeri.
- **Cliccare su ogni metrica** per aprire la sua definizione, con un piccolo esempio
  disegnato e cosa vuol dire per quella rete.
- **Confrontare due reti**: valori affiancati e le differenze spiegate.
- **Analizzare una rete propria**: si incolla o si carica un elenco di collegamenti
  (`a;b`, `a,b`, tab o spazi, una coppia per riga) e si ottengono metriche, spiegazione,
  disegno e gli hub (i nodi più collegati e quelli che fanno da ponte).
- **Pubblicarla** nella sezione *Reti degli utenti*, con un titolo, un tipo
  (argomenti, persone, biologia, altro), un nome a scelta o in forma anonima,
  e se si vuole una definizione per ogni hub. Chi l'ha pubblicata può modificare
  le definizioni o cancellarla.
- **Salvare le reti preferite** (con login).

Un esempio tra le reti degli utenti: i concetti di un libro di microbiologia, collegati
se compaiono nelle stesse pagine dell'indice analitico (586 concetti, 1006 collegamenti).
Gli hub che ne escono (E. coli, proteine, azoto, DNA, virus, linfociti T…) sono gli
argomenti che tengono insieme il libro.

## Online

- **Sito:** https://catalogo-reti.vercel.app
- **API:** https://catalogo-reti-api.vercel.app (documentazione su [/docs](https://catalogo-reti-api.vercel.app/docs))
- **Database:** PostgreSQL su Neon (Francoforte)

Sito e API sono due progetti Vercel dallo stesso repository (Root Directory `frontend` e `backend`).
Ogni merge su `main` li rimette online da soli.

## Avvio

Il progetto ha due cartelle: `backend/` (FastAPI, database, script, test) e `frontend/` (Next.js).

Per il backend, nel terminale Ubuntu (anche su Windows con WSL), Mac o Linux, **dalla cartella `backend/`**:

**La prima volta, tutto in un comando:**

```bash
bash avvia.sh
```

Crea l'ambiente Python, installa le librerie, crea `.env` e il database, carica tabelle
e dati iniziali e lancia i test.

**A mano, passo per passo:**

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-script.txt   # le librerie dell'API più scipy, per i disegni
cp .env.example .env            # poi in .env scrivi una SECRET_KEY

createdb catalogo_reti
psql -d catalogo_reti -f db/schema.sql
psql -d catalogo_reti -f db/seed.sql

fastapi dev main.py         # poi apri http://localhost:8000/docs
```

**Il sito**, in un secondo terminale (con il backend acceso), **dalla cartella `frontend/`**:

```bash
npm install                 # solo la prima volta
npm run dev                 # poi apri http://localhost:3000
```

Il sito chiede i dati all'API su `http://localhost:8000`. Per usarne un'altra (per esempio
quella online) si imposta la variabile `NEXT_PUBLIC_API_URL`.

Prima di caricare modifiche: `npx eslint .` (codice scritto bene) e `npm run build`
(il sito si costruisce come online).

**Aggiornare un database che esiste già** (per esempio quello online) senza perdere i dati:

```bash
psql "$INDIRIZZO_DEL_DATABASE" -f db/aggiorna_2026_12.sql
```

Aggiunge le colonne e la tabella nuove solo se mancano, quindi si può lanciare più volte.

## Importare le reti (metriche, disegni e storie)

```bash
source .venv/bin/activate
python -m scripts.importa_reti
```

Scarica 20 reti da [Netzschleuder](https://networks.skewed.de), calcola le metriche e il
disegno con networkx e salva tutto nel database, con una spiegazione in parole semplici e
la storia della rete. Ci mette qualche minuto. Si può rilanciare: le reti già presenti
vengono aggiornate, non duplicate.
Attenzione: `bash avvia.sh` ricrea le tabelle da zero, quindi dopo va rilanciato anche questo.

- `scripts/metriche.py`: i calcoli e le frasi (nessun internet, nessun database: si testa da solo)
- `scripts/disegno.py`: la posizione dei nodi e il colore delle comunità
- `scripts/storie.py`: la storia di ogni rete, con le fonti
- `scripts/nodi.py`: cosa sono nodi e collegamenti, e come leggere nomi e gruppi dei nodi
  (`python -m scripts.colonne_nodi` mostra quali informazioni hanno i nodi di ogni rete)
- `scripts/importa_reti.py`: l'elenco delle reti, il download e il salvataggio

I tratti tipici di ogni tipo di rete sono in `frontend/lib/tratti.js`, con le stesse soglie
delle spiegazioni.

Le spiegazioni sono costruite con regole a partire dai numeri, con i termini di paragone
di M. Newman, *Networks: An Introduction* (Oxford University Press, 2010):

- **clustering** (§8.6): calcolato come nel libro e confrontato con quello atteso in una
  rete casuale con **gli stessi gradi** dei nodi (eq. 8.24). Una rete casuale qualsiasi
  sarebbe un paragone sbagliato quando ci sono hub: il caso da solo crea già molti triangoli;
- **assortatività** (§8.7): le reti sociali tendono ad averla positiva, quelle biologiche e
  tecnologiche negativa; la spiegazione dice se la rete si comporta come il suo tipo.
- **densità**: la quota di collegamenti presenti su tutti quelli possibili. Le reti reali
  sono quasi sempre rade;
- **distanza media** (§8.2): quanti passi servono in media per andare da un nodo a un altro,
  calcolata nel pezzo principale della rete. Pochi passi = "mondo piccolo";
- **comunità e modularità** (cap. 7): i gruppi si trovano con il metodo di Louvain, sempre
  nel pezzo principale; la modularità (da 0 a 1) dice quanto sono netti.

Nel confronto tra due reti vengono prima le metriche che **non dipendono dalla dimensione**
(clustering rispetto al caso, distanza media, modularità, assortatività), così si possono
confrontare anche una rete di 34 nodi e una di 1.500. La dimensione viene per ultima.

## Test

```bash
pytest
```

Il database dei test (`catalogo_reti_test`) viene creato in automatico la prima volta,
e prima di ogni test le tabelle vengono ricreate da zero: i tuoi dati non vengono toccati.

## Le tabelle

| Tabella | Cosa ricorda | Relazioni |
|---|---|---|
| `utenti` | chi usa l'app | |
| `domini` | biologia, collaborazioni, ecologia, infrastrutture, neuroscienze, sociali | un dominio ha tante reti (uno a molti) |
| `reti` | le reti del catalogo: metriche, disegno, storia e fonti | appartiene a un dominio |
| `tag` | parole chiave | |
| `reti_tag` | tabella ponte | reti ↔ tag (molti a molti) |
| `preferiti` | chi ha salvato cosa, e quando | utenti ↔ reti (molti a molti) |
| `reti_utenti` | le reti pubblicate dagli utenti: testo, analisi, tipo, definizioni degli hub | appartiene a un utente (uno a molti) |

## Le rotte

| Rotta | Cosa fa | Login |
|---|---|---|
| `GET /salute` | l'app è viva? | no |
| `GET /domini` | elenco domini | no |
| `GET /tag` | elenco tag | no |
| `GET /reti?dominio_id=&tag=` | catalogo con filtri | no |
| `GET /reti/confronta?a=&b=` | confronta due reti: valori affiancati, quale è più alto, differenze a parole (400 se è la stessa rete; 404 se una non esiste) | no |
| `GET /reti/{rete_id}` | dettaglio di una rete, con storia e fonti (404 se non esiste) | no |
| `GET /reti/{rete_id}/disegno` | posizione, comunità e grado dei nodi, e i collegamenti (404 se la rete non c'è o è troppo grande da disegnare) | no |
| `POST /analizza` | analizza una rete incollata: metriche, spiegazione, disegno, hub (400 se il testo non si legge; 413 se è troppo grande) | no |
| `GET /reti-utenti?tipo=` | le reti pubblicate dagli utenti, con filtro per tipo | no |
| `GET /reti-utenti/{id}` | una rete pubblicata, con analisi e definizioni | no |
| `POST /reti-utenti` | pubblica una rete (201); l'analisi la rifà il server | sì |
| `PUT /reti-utenti/{id}/definizioni` | modifica le definizioni degli hub (403 se la rete è di un altro) | sì |
| `DELETE /reti-utenti/{id}` | cancella una rete pubblicata (204; 403 se è di un altro) | sì |
| `POST /utenti` | registrazione (201; 409 se l'email c'è già; 422 se la password ha meno di 8 caratteri) | no |
| `POST /login` | restituisce il biglietto (token JWT, valido 30 minuti); 401 se email o password sono sbagliate | no |
| `GET /me` | chi sono (401 senza biglietto, o se è falso o scaduto) | sì |
| `GET /preferiti` | i miei preferiti | sì |
| `POST /reti/{rete_id}/preferito` | salva (201; 404 se la rete non esiste; 409 se già salvata) | sì |
| `DELETE /reti/{rete_id}/preferito` | togli (204; 404 se non era salvata) | sì |

Le rotte con "login: sì" vogliono l'intestazione `Authorization: Bearer <biglietto>`,
che si ottiene da `POST /login`. Su `/docs` si usa il lucchetto **Authorize**.
L'utente lo riconosce il server dal biglietto: nessuno può toccare i preferiti
o le reti pubblicate di un altro.

## Scelte

- **Le metriche del catalogo sono salvate, non calcolate al volo.** Si ricavano dal file
  della rete, che non sta nel database, e calcolarle richiede tempo. Le scrive lo script di
  importazione una volta sola; l'API le legge e basta. Le reti caricate dagli utenti invece
  si analizzano al momento, con un limite di 5.000 nodi e 20.000 collegamenti.
- **Il disegno si calcola una volta e si salva** come elenco di coordinate (JSONB).
  Ogni pezzo della rete viene disposto per conto suo e poi i pezzi vengono affiancati:
  altrimenti i nodi isolati finiscono lontanissimi e il pezzo principale diventa un puntino.
  Oltre 2.000 nodi o 10.000 collegamenti la rete non viene disegnata, perché diventa una macchia.
- **Il server rifà l'analisi quando si pubblica una rete**: non si fida dei numeri
  mandati dal browser.
- **Le definizioni degli hub le scrive chi pubblica**, con parole sue o da fonti aperte
  (per esempio Wikipedia o OpenStax), mai copiate da un libro. Se un hub non ha
  definizione, il sito mostra un link per cercarlo su Wikipedia.
- **`domini` è una tabella e non una lista fissa con `CHECK`**: ogni dominio ha una
  descrizione e ne arriveranno di nuovi con nuove reti.
- **Lo stato della rete** (`da_importare`, `importata`, `errore`) dice se le metriche
  sono pronte. Un vincolo nel database impedisce che una rete risulti "importata" senza metriche.
- **I permessi si controllano nel backend**: ogni utente vede e modifica solo i propri
  preferiti e le proprie reti.
- **Password solo come hash** (`pwdlib` con argon2), chiave dei token solo sul server.
- **Catalogo pubblico, preferiti e pubblicazione con login**: chiunque può esplorare e
  analizzare, il login serve per salvare.
- **Indici sulle colonne dei filtri** (`reti.dominio_id`, `reti_tag.tag_id`): i filtri del
  catalogo restano veloci anche con molte reti.
- **Comunità e distanze sul pezzo principale.** Una rete spezzata in tanti pezzi
  (netscience ne ha centinaia) avrebbe centinaia di "comunità" fatte da un nodo o due:
  un numero vero ma che non dice niente.
- **Metriche non calcolabili = vuote (NULL), mai 0.** Se tutti i nodi hanno lo stesso grado
  l'assortatività non è definita: la scheda mostra "non calcolabile" invece di un numero falso.
- **Versioni delle librerie fissate** in `requirements.txt`: senza numero, a ogni messa
  online si installerebbe l'ultima uscita, e una combinazione nuova può rompere l'API.

## Idee per il futuro

- **Unire le reti di più materie** (per esempio tutti gli esami di una laurea in biologia)
  per trovare gli argomenti che tornano ovunque.
- **Definizioni per tutti i nodi**, non solo per gli hub.
- **Versione in inglese** del sito e delle spiegazioni.
- **Altre reti** nel catalogo.
- **Disegnare anche le reti grandi**, per esempio solo il loro nucleo più collegato.

## Fonti

- **Dati delle reti:** [Netzschleuder](https://networks.skewed.de), il catalogo di reti di Tiago Peixoto. Tutte le 20 reti
  vengono da lì; ogni rete ha il suo articolo originale, citato nella sua pagina sul sito e su Netzschleuder (per esempio
  W. W. Zachary, 1977, per il club di karate).
- **Teoria:** M. Newman, *Networks: An Introduction* (Oxford University Press, 2010), per le definizioni delle
  metriche e per il confronto con le reti casuali.
- **networkx:** l'ho conosciuto con il corso [NetPy](https://github.com/lovre/netpy24) su GitHub;
  la documentazione è su [networkx.org](https://networkx.org).
- **Altri archivi:** [Network Repository](https://networkrepository.com) raccoglie migliaia di reti con le loro
  statistiche. L'ho guardato per capire cosa aggiunge questo progetto: le spiegazioni a parole dei numeri.
