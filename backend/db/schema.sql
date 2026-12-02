-- Catalogo di Reti: schema del database
-- Caricalo con:  psql -d catalogo_reti -f db/schema.sql
-- Attenzione: cancella e ricrea tutte le tabelle (anche i dati).

-- Il file è in UTF-8 (lettere accentate): su Windows psql userebbe un'altra codifica.
SET client_encoding = 'UTF8';

DROP TABLE IF EXISTS preferiti, reti_tag, reti, tag, domini, utenti;

-- Chi usa l'app. Serve per il login e per i preferiti.
CREATE TABLE utenti (
    id              SERIAL PRIMARY KEY,
    email           TEXT NOT NULL UNIQUE,
    nome            TEXT NOT NULL,
    password_hash   TEXT NOT NULL,              -- mai la password in chiaro
    ruolo           TEXT NOT NULL DEFAULT 'utente' CHECK (ruolo IN ('utente', 'admin')),
    registrato_il   TIMESTAMP NOT NULL DEFAULT now()
);

-- L'ambito scientifico di una rete. È una tabella (e non un CHECK)
-- perché ogni dominio ha dati propri (la descrizione) e ne arriveranno di nuovi.
CREATE TABLE domini (
    id              SERIAL PRIMARY KEY,
    nome            TEXT NOT NULL UNIQUE,
    descrizione     TEXT NOT NULL
);

-- Parole chiave libere per filtrare il catalogo.
CREATE TABLE tag (
    id              SERIAL PRIMARY KEY,
    nome            TEXT NOT NULL UNIQUE
);

-- Le reti del catalogo.
-- Le metriche sono SALVATE e non calcolate al volo: si ricavano dal file
-- della rete, che non sta nel database, e calcolarle richiede tempo.
-- Le scrive lo script di importazione, una volta sola.
CREATE TABLE reti (
    id                      SERIAL PRIMARY KEY,
    nome                    TEXT NOT NULL UNIQUE,   -- nome su Netzschleuder, es. 'diseasome'
    titolo                  TEXT NOT NULL,          -- nome leggibile, es. 'Malattie e geni'
    descrizione             TEXT NOT NULL,
    fonte_url               TEXT NOT NULL,
    dominio_id              INTEGER NOT NULL REFERENCES domini(id),   -- uno a molti
    stato                   TEXT NOT NULL DEFAULT 'da_importare'
                            CHECK (stato IN ('da_importare', 'importata', 'errore')),

    -- metriche: vuote finché la rete non è importata
    n_nodi                  INTEGER CHECK (n_nodi >= 0),
    n_archi                 INTEGER CHECK (n_archi >= 0),
    grado_medio             NUMERIC(10, 3) CHECK (grado_medio >= 0),
    n_componenti            INTEGER CHECK (n_componenti >= 1),
    quota_componente_gigante NUMERIC(4, 3) CHECK (quota_componente_gigante BETWEEN 0 AND 1),
    clustering              NUMERIC(4, 3) CHECK (clustering BETWEEN 0 AND 1),
    -- clustering atteso in una rete casuale con gli stessi gradi (Newman, eq. 8.24):
    -- il termine di paragone per dire se il clustering è "alto" o "basso"
    clustering_casuale      NUMERIC(4, 3) CHECK (clustering_casuale BETWEEN 0 AND 1),
    assortativita           NUMERIC(4, 3) CHECK (assortativita BETWEEN -1 AND 1),
    n_comunita              INTEGER CHECK (n_comunita >= 1),
    -- metriche che NON dipendono dalla dimensione della rete: si possono confrontare tra reti
    densita                 NUMERIC(7, 6) CHECK (densita BETWEEN 0 AND 1),        -- collegamenti presenti / possibili
    modularita              NUMERIC(4, 3) CHECK (modularita BETWEEN -1 AND 1),    -- quanto sono nette le comunità
    distanza_media          NUMERIC(6, 2) CHECK (distanza_media >= 0),            -- passi medi tra due nodi

    spiegazione             TEXT,          -- cosa significano i numeri, in parole semplici
    importata_il            TIMESTAMP,

    -- coerenza: una rete "importata" deve avere le metriche principali
    CHECK (stato <> 'importata'
           OR (n_nodi IS NOT NULL AND n_archi IS NOT NULL AND importata_il IS NOT NULL))
);

-- Tabella ponte: una rete ha tanti tag, un tag sta su tante reti (molti a molti).
CREATE TABLE reti_tag (
    rete_id         INTEGER NOT NULL REFERENCES reti(id) ON DELETE CASCADE,
    tag_id          INTEGER NOT NULL REFERENCES tag(id) ON DELETE CASCADE,
    PRIMARY KEY (rete_id, tag_id)
);

-- Indici sulle colonne usate dai filtri del catalogo: le ricerche per dominio
-- e per tag restano veloci anche con molte reti.
-- (reti_tag per rete_id è già coperta dalla chiave primaria.)
CREATE INDEX reti_dominio_id_idx ON reti (dominio_id);
CREATE INDEX reti_tag_tag_id_idx ON reti_tag (tag_id);

-- Un utente salva una rete: ha un "chi" e un "quando", quindi è un'entità.
-- Utenti e reti sono in relazione molti a molti attraverso questa tabella.
CREATE TABLE preferiti (
    id              SERIAL PRIMARY KEY,
    utente_id       INTEGER NOT NULL REFERENCES utenti(id) ON DELETE CASCADE,
    rete_id         INTEGER NOT NULL REFERENCES reti(id) ON DELETE CASCADE,
    salvato_il      TIMESTAMP NOT NULL DEFAULT now(),
    UNIQUE (utente_id, rete_id)          -- la stessa rete non si salva due volte
);
