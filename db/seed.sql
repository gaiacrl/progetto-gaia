-- Dati iniziali del Catalogo di Reti
-- Caricalo DOPO lo schema:  psql -d catalogo_reti -f db/seed.sql
-- Le metriche delle reti restano vuote: le scriverà lo script di importazione.

-- Il file è in UTF-8 (lettere accentate): su Windows psql userebbe un'altra codifica.
SET client_encoding = 'UTF8';

INSERT INTO domini (nome, descrizione) VALUES
    ('biologia',       'Reti di geni, proteine e malattie: come sono collegati i pezzi di un organismo.'),
    ('collaborazioni', 'Reti di persone che lavorano insieme, ad esempio scienziati che firmano articoli insieme.'),
    ('neuroscienze',   'Reti del cervello e dei neuroni: regioni o cellule nervose collegate tra loro.'),
    ('sociali',        'Reti di persone, animali o personaggi e delle loro relazioni: amicizie, incontri, partite.');

INSERT INTO tag (nome) VALUES
    ('malattie'), ('geni'), ('proteine'), ('lievito'),
    ('co-autori'), ('scienza'), ('cervello'), ('bipartita');

INSERT INTO reti (nome, titolo, descrizione, fonte_url, dominio_id) VALUES
    ('diseasome', 'Malattie e geni',
     'Malattie genetiche e geni umani: una malattia è collegata a un gene se mutazioni di quel gene sono associate alla malattia.',
     'https://networks.skewed.de/net/diseasome',
     (SELECT id FROM domini WHERE nome = 'biologia')),
    ('collins_yeast', 'Proteine del lievito',
     'Interazioni tra proteine nel lievito di birra: due proteine sono collegate se lavorano insieme nella cellula.',
     'https://networks.skewed.de/net/collins_yeast',
     (SELECT id FROM domini WHERE nome = 'biologia')),
    ('netscience', 'Collaborazioni in network science',
     'Scienziati che studiano le reti: due persone sono collegate se hanno firmato almeno un articolo insieme.',
     'https://networks.skewed.de/net/netscience',
     (SELECT id FROM domini WHERE nome = 'collaborazioni')),
    ('budapest_connectome', 'Connettoma umano',
     'Regioni del cervello umano: due regioni sono collegate se le unisce un fascio di fibre nervose.',
     'https://networks.skewed.de/net/budapest_connectome',
     (SELECT id FROM domini WHERE nome = 'neuroscienze'));

INSERT INTO reti_tag (rete_id, tag_id)
SELECT r.id, t.id
FROM reti r
JOIN tag t ON (r.nome, t.nome) IN (
    ('diseasome', 'malattie'), ('diseasome', 'geni'), ('diseasome', 'bipartita'),
    ('collins_yeast', 'proteine'), ('collins_yeast', 'lievito'),
    ('netscience', 'co-autori'), ('netscience', 'scienza'),
    ('budapest_connectome', 'cervello')
);

-- FINTO: utente di prova da usare finché non c'è il login.
-- La password non funziona: il valore non è un vero hash. Da togliere dopo il login.
INSERT INTO utenti (email, nome, password_hash) VALUES
    ('prova@esempio.it', 'Utente di prova', 'FINTO-nessuna-password');
