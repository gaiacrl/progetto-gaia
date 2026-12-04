# NetReader • Catalogo di Reti (ﾉ◕ヮ◕)ﾉ*:･ﾟ✧

Un catalogo di reti reali (biologiche, scientifiche, cerebrali) in cui ogni metrica
è spiegata in parole semplici, per capire com'è fatta una rete anche senza essere esperti.

Stack: PostgreSQL · FastAPI + SQLAlchemy · networkx · Next.js + React + Tailwind

L'idea completa, riquadro per riquadro, è in [CANVAS.md](CANVAS.md).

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
pip install -r requirements.txt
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

## Importare le reti (metriche e spiegazioni)

```bash
source .venv/bin/activate
python -m scripts.importa_reti
```

Scarica 10 reti da [Netzschleuder](https://networks.skewed.de), calcola le metriche con
networkx e le salva nel database, con una spiegazione in parole semplici. Ci mette qualche
minuto. Si può rilanciare: le reti già presenti vengono aggiornate, non duplicate.
Attenzione: `bash avvia.sh` ricrea le tabelle da zero, quindi dopo va rilanciato anche questo.

- `scripts/metriche.py`: i calcoli e le frasi (nessun internet, nessun database: si testa da solo)
- `scripts/importa_reti.py`: l'elenco delle reti, il download e il salvataggio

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
| `domini` | biologia, collaborazioni, neuroscienze, sociali | un dominio ha tante reti (uno a molti) |
| `reti` | le reti e le loro metriche | appartiene a un dominio |
| `tag` | parole chiave | |
| `reti_tag` | tabella ponte | reti ↔ tag (molti a molti) |
| `preferiti` | chi ha salvato cosa, e quando | utenti ↔ reti (molti a molti) |

## Le rotte

| Rotta | Cosa fa | Login |
|---|---|---|
| `GET /salute` | l'app è viva? | no |
| `GET /domini` | elenco domini | no |
| `GET /tag` | elenco tag | no |
| `GET /reti?dominio_id=&tag=` | catalogo con filtri | no |
| `GET /reti/confronta?a=&b=` | confronta due reti: valori affiancati, quale è più alto, differenze a parole (400 se è la stessa rete; 404 se una non esiste) | no |
| `GET /reti/{rete_id}` | dettaglio di una rete (404 se non esiste) | no |
| `POST /utenti` | registrazione (201; 409 se l'email c'è già; 422 se la password ha meno di 8 caratteri) | no |
| `POST /login` | restituisce il biglietto (token JWT, valido 30 minuti); 401 se email o password sono sbagliate | no |
| `GET /me` | chi sono (401 senza biglietto, o se è falso o scaduto) | sì |
| `GET /preferiti` | i miei preferiti | sì |
| `POST /reti/{rete_id}/preferito` | salva (201; 404 se la rete non esiste; 409 se già salvata) | sì |
| `DELETE /reti/{rete_id}/preferito` | togli (204; 404 se non era salvata) | sì |

Le rotte con "login: sì" vogliono l'intestazione `Authorization: Bearer <biglietto>`,
che si ottiene da `POST /login`. Su `/docs` si usa il lucchetto **Authorize**.
L'utente lo riconosce il server dal biglietto: nessuno può toccare i preferiti di un altro.

## Scelte

- **Le metriche sono salvate, non calcolate al volo.** Si ricavano dal file della rete,
  che non sta nel database, e calcolarle richiede tempo. Le scrive lo script di
  importazione una volta sola; l'API le legge e basta.
- **`domini` è una tabella e non una lista fissa con `CHECK`**: ogni dominio ha una
  descrizione e ne arriveranno di nuovi con nuove reti.
- **Lo stato della rete** (`da_importare`, `importata`, `errore`) dice se le metriche
  sono pronte. Un vincolo nel database impedisce che una rete risulti "importata" senza metriche.
- **I permessi si controllano nel backend**: ogni utente vede e modifica solo i propri preferiti.
- **Catalogo pubblico, preferiti riservati**: chiunque può esplorare, il login serve per salvare.
- **Indici sulle colonne dei filtri** (`reti.dominio_id`, `reti_tag.tag_id`): i filtri del
  catalogo restano veloci anche con molte reti.
- **Comunità e distanze sul pezzo principale.** Una rete spezzata in tanti pezzi
  (netscience ne ha centinaia) avrebbe centinaia di "comunità" fatte da un nodo o due:
  un numero vero ma che non dice niente.
- **Metriche non calcolabili = vuote (NULL), mai 0.** Se tutti i nodi hanno lo stesso grado
  l'assortatività non è definita: la scheda mostra "non calcolabile" invece di un numero falso.

## Rischi e decisioni (confronto con più IA)

Ho chiesto un'analisi dei rischi a Claude, Gemini, Kimi, ChatGPT e Grok con lo stesso
prompt (ruolo: critico), poi ho deciso io cosa accettare e cosa rifiutare.

| Rischio o proposta | Decisione | Perché |
|---|---|---|
| Reti grandi troppo lente da analizzare | Accettata: 10 reti piccole, metriche calcolate una volta | Tutte le IA d'accordo |
| Messa online all'ultimo momento | Accettata: prima online il backend, poi il sito, con margine prima della demo | Il primo deploy fa sempre uscire problemi |
| Login che espone password o token | Accettata: password solo come hash, chiave JWT solo sul server, account di prova | Dati personali |
| Preferiti non isolati tra utenti | Accettata: test con due utenti, l'utente lo riconosce il server dal token | Sicurezza |
| Metriche non definite (NaN) | Accettata: salvate come NULL, mostrate "non calcolabile" | Un numero falso inganna chi impara |
| Confronto di una rete con se stessa | Errore 400 "Scegli due reti diverse" (non "nessuna differenza") | Più chiaro nel sito, facile da testare |
| Disegnare il grafo della rete | Rifiutata per ora | Su reti reali diventa una "macchia"; meglio schede e barre |
| passlib + bcrypt per le password (proposta di Grok) | Rifiutata: uso `pwdlib[argon2]` | È la libreria del corso, più aggiornata |
| Server gratuito che "si addormenta" | Accettata: aprire il sito 15 minuti prima, video di backup | Demo senza sorprese |

## Cosa non fa (ancora)

Per ora il catalogo mostra solo le 10 reti già analizzate. Ho intenzione di aggiungere:

- **caricare reti proprie**: chi usa il sito inserisce i suoi nodi e collegamenti e ottiene
  la stessa scheda con metriche e spiegazioni;
- **calcolare le metriche dal vivo**, per le reti caricate dagli utenti;
- **disegnare il grafo interattivo**, almeno per le reti piccole, dove si legge bene.

Non sono previsti commenti, funzioni social o un chatbot.

## Fonti

- **Dati delle reti:** [Netzschleuder](https://networks.skewed.de), il catalogo di reti di Tiago Peixoto. Tutte le 10 reti
  vengono da lì; ogni rete ha il suo articolo originale, citato nella sua pagina su Netzschleuder (per esempio
  W. W. Zachary, 1977, per il club di karate).
- **Teoria:** M. Newman, *Networks: An Introduction* (Oxford University Press, 2010), per le definizioni delle
  metriche e per il confronto con le reti casuali.
- **networkx:** l'ho conosciuto con il corso [NetPy](https://github.com/lovre/netpy24) su GitHub;
  la documentazione è su [networkx.org](https://networkx.org).
- **Altri archivi:** [Network Repository](https://networkrepository.com) raccoglie migliaia di reti con le loro
  statistiche. L'ho guardato per capire cosa aggiunge questo progetto: le spiegazioni a parole dei numeri.
