# Catalogo di Reti

Un catalogo di reti reali (biologiche, scientifiche, cerebrali) in cui ogni metrica
è spiegata in parole semplici, per capire com'è fatta una rete anche senza essere esperti.

Stack: PostgreSQL · FastAPI + SQLAlchemy · networkx · Next.js + React + Tailwind

L'idea completa, riquadro per riquadro, è in [CANVAS.md](CANVAS.md).

## Avvio

**Windows (PowerShell)**

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env          # poi apri .env e scrivi la tua password di PostgreSQL

createdb -U postgres catalogo_reti
psql -U postgres -d catalogo_reti -f db/schema.sql
psql -U postgres -d catalogo_reti -f db/seed.sql

fastapi dev app/main.py         # poi apri http://localhost:8000/docs
```

**Mac / Linux**

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env            # poi in .env usa la riga per Mac / Linux

createdb catalogo_reti
psql -d catalogo_reti -f db/schema.sql
psql -d catalogo_reti -f db/seed.sql

fastapi dev app/main.py         # poi apri http://localhost:8000/docs
```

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
| `domini` | biologia, collaborazioni, neuroscienze | un dominio ha tante reti (uno a molti) |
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
| `GET /reti/{rete_id}` | dettaglio di una rete (404 se non esiste) | no |
| `GET /preferiti` | i miei preferiti | sì |
| `POST /reti/{rete_id}/preferito` | salva (201; 404 se la rete non esiste; 409 se già salvata) | sì |
| `DELETE /reti/{rete_id}/preferito` | togli (204; 404 se non era salvata) | sì |

Finché il login non c'è, le rotte riservate usano un utente di prova (`UTENTE_FINTO`
in `app/finto.py`). Per trovare tutto ciò che va sostituito: `grep -rn FINTO app/`.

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

## Cosa NON fa

Caricare reti proprie, calcolare metriche dal vivo, disegnare il grafo interattivo,
commenti e funzioni social, chatbot.
