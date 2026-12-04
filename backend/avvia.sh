#!/usr/bin/env bash
# Prepara il progetto la prima volta. Da lanciare nel terminale Ubuntu,
# dentro la cartella del progetto, con:   bash avvia.sh
# Si può rilanciare: i passi già fatti vengono saltati.

set -e
cd "$(dirname "$0")"

echo "== 1/5 Ambiente virtuale Python (.venv)"
if [ ! -d .venv ]; then
    python3 -m venv .venv
fi
source .venv/bin/activate

echo "== 2/5 Librerie (requirements-script.txt: quelle del sito + scipy per lo script)"
pip install --quiet -r requirements-script.txt

echo "== 3/5 File .env"
if [ ! -f .env ]; then
    cp .env.example .env
    echo "   creato .env da .env.example"
else
    echo "   .env c'è già, lo lascio com'è"
fi

echo "== 4/5 Database catalogo_reti: tabelle e dati iniziali"
createdb catalogo_reti 2>/dev/null && echo "   database creato" || echo "   il database c'è già"
psql -q -d catalogo_reti -v ON_ERROR_STOP=1 -f db/schema.sql 2>&1 | grep -v NOTICE || true
psql -q -d catalogo_reti -v ON_ERROR_STOP=1 -f db/seed.sql
psql -d catalogo_reti -c "SELECT titolo FROM reti ORDER BY titolo;"

echo "== 5/5 Test"
pytest -q

echo
echo "Tutto pronto. Per avviare le API:"
echo "   source .venv/bin/activate"
echo "   fastapi dev main.py"
echo "poi apri nel browser: http://localhost:8000/docs"
