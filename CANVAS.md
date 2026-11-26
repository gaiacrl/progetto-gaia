# Canvas: Catalogo di Reti

## 1 · La frase
Un catalogo di reti reali in cui ogni metrica è spiegata in parole semplici, per capire
com'è fatta una rete anche senza essere esperti.

## 2 · Per chi
Studenti che seguono un primo corso di network science (biologia, bioinformatica, data science)
e vogliono capire le reti su esempi veri.

## 3 · Il problema
Oggi i dataset di reti si trovano su Netzschleuder, ma ogni rete è una tabella di simboli
(⟨k⟩, r, c, λh) con definizioni da manuale. Uno studente che inizia vede "r = −0,26" e non sa
cosa vuol dire per quella rete. E per confrontare due reti deve aprire due pagine e mettere
i numeri a confronto da solo.

## 4 · Le funzioni
1. Sfogliare il catalogo e filtrarlo per dominio o tag
2. Aprire una rete: metriche + spiegazione in parole semplici
3. Salvare reti nei preferiti

**NON fa:** caricare reti proprie, calcolare metriche dal vivo, disegnare il grafo interattivo,
commenti o funzioni social, chatbot.

## 5 · Le schermate
1. Catalogo: elenco delle reti con filtri per dominio e tag
2. Dettaglio rete: descrizione, metriche, spiegazione, pulsante ⭐
3. Login / registrazione
4. I miei preferiti

## 6 · I dati
- **Utenti**: email, nome, password (salvata come impronta), ruolo
- **Domini**: nome (biologia, collaborazioni, neuroscienze), descrizione
- **Reti**: nome, titolo, descrizione, fonte, dominio, stato dell'importazione, metriche
  (nodi, archi, grado medio, componenti, componente gigante, clustering, assortatività, comunità),
  spiegazione
- **Tag**: nome (es. proteine, malattie, co-autori)
- **Preferiti**: chi ha salvato quale rete, e quando

Relazioni: un dominio ha tante reti (uno a molti); reti e tag molti a molti;
utenti e reti molti a molti attraverso i preferiti.

## 7 · Le azioni
- **Sfogliare** → legge reti, domini, tag · non scrive niente
- **Aprire una rete** → legge la rete, il suo dominio e i suoi tag · non scrive niente
- **Preferiti** → legge i preferiti dell'utente · scrive (aggiunge / toglie) una riga in preferiti

Le metriche le scrive uno script Python (networkx) una volta sola, quando la rete viene importata.

## 8 · Chi può fare cosa
- **Ospite** (non loggato): vede catalogo e schede delle reti
- **Utente loggato**: in più gestisce i *suoi* preferiti, e solo i suoi
- **Admin**: importa le reti e gestisce domini e tag tramite lo script
- **Chi conferma**: nessuno, non ci sono contenuti degli utenti da approvare
