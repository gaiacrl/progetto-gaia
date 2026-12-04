-- Aggiorna un database creato prima di dicembre 2026, senza cancellare niente.
-- Si può lanciare più volte: le parti già fatte vengono saltate.
--   psql -d catalogo_reti -f db/aggiorna_2026_12.sql        (in locale)
--   psql "$NEON_URL" -f db/aggiorna_2026_12.sql             (online)
SET client_encoding = 'UTF8';

ALTER TABLE reti ADD COLUMN IF NOT EXISTS disegno JSONB;
ALTER TABLE reti ADD COLUMN IF NOT EXISTS storia TEXT;
ALTER TABLE reti ADD COLUMN IF NOT EXISTS storia_fonti TEXT;

CREATE TABLE IF NOT EXISTS reti_utenti (
    id              SERIAL PRIMARY KEY,
    utente_id       INTEGER NOT NULL REFERENCES utenti(id) ON DELETE CASCADE,
    titolo          TEXT NOT NULL CHECK (length(titolo) BETWEEN 1 AND 120),
    descrizione     TEXT NOT NULL DEFAULT '',
    pseudonimo      TEXT,
    tipo            TEXT NOT NULL DEFAULT 'altro'
                    CHECK (tipo IN ('argomenti', 'persone', 'biologia', 'altro')),
    testo           TEXT NOT NULL,
    analisi         JSONB NOT NULL,
    definizioni     JSONB NOT NULL DEFAULT '{}',
    n_nodi          INTEGER NOT NULL CHECK (n_nodi >= 0),
    n_archi         INTEGER NOT NULL CHECK (n_archi >= 0),
    pubblicata_il   TIMESTAMP NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS reti_utenti_utente_id_idx ON reti_utenti (utente_id);

-- Per chi aveva già creato la tabella prima del campo "tipo"
ALTER TABLE reti_utenti ADD COLUMN IF NOT EXISTS tipo TEXT NOT NULL DEFAULT 'altro'
    CHECK (tipo IN ('argomenti', 'persone', 'biologia', 'altro'));

-- Il nodo più collegato di ogni rete (serve per riconoscere gli hub)
ALTER TABLE reti ADD COLUMN IF NOT EXISTS grado_massimo INTEGER CHECK (grado_massimo >= 0);

-- I domini delle reti aggiunte dopo: ecologia e infrastrutture
INSERT INTO domini (nome, descrizione) VALUES
    ('ecologia',       'Reti alimentari: chi mangia chi in un ecosistema.'),
    ('infrastrutture', 'Reti costruite dall''uomo per trasportare qualcosa, come la corrente elettrica.')
ON CONFLICT (nome) DO NOTHING;

-- Cosa sono i nodi e cosa vuol dire un collegamento, per ogni rete
ALTER TABLE reti ADD COLUMN IF NOT EXISTS cosa_nodi TEXT;
ALTER TABLE reti ADD COLUMN IF NOT EXISTS cosa_collegamenti TEXT;

-- Gli hub delle reti del catalogo
ALTER TABLE reti ADD COLUMN IF NOT EXISTS hub JSONB;
-- (una colonna provata e poi non usata)
ALTER TABLE reti DROP COLUMN IF EXISTS hub_cercabili;
