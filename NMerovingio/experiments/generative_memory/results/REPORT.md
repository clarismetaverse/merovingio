# Panoptikon v0.7 · Formazione e memoria dei Generic Spaces

Ogni condizione usa 16 codifiche dal seed 0 e 8 varianti della figura. Il sistema dispone di 2 aperture dopo il fuoco iniziale. Le tabelle principali riportano 8192 dimensioni.

## Formazione della seconda coppia angolare

Ogni riga misura quante volte il sistema ha formato la coppia in D e ha posto la domanda sulla sua uguaglianza. La verifica SAS avviene solo alla fine. Il conteggio delle mosse include i tentativi senza esito.

| Figura | Concorrenti | Memoria | Gruppo in D | Domanda | Mosse medie | Verifica SAS |
|---|---:|---|---:|---:|---:|---:|
| bisector_complete | 0 | frozen | 46.9% | 46.9% | 1.78 | 46.9% |
| bisector_complete | 0 | vector | 100.0% | 100.0% | 1.00 | 100.0% |
| bisector_complete | 0 | shuffled | 0.0% | 0.0% | 2.00 | 0.0% |
| bisector_complete | 0 | symbolic | 100.0% | 100.0% | 1.00 | 100.0% |
| bisector_complete | 0 | direct | 100.0% | 100.0% | 1.00 | 100.0% |
| bisector_complete | 0 | random | 38.3% | 38.3% | 1.78 | 38.3% |
| bisector_complete | 2 | frozen | 7.0% | 7.0% | 1.97 | 7.0% |
| bisector_complete | 2 | vector | 100.0% | 100.0% | 1.00 | 100.0% |
| bisector_complete | 2 | shuffled | 0.0% | 0.0% | 2.00 | 0.0% |
| bisector_complete | 2 | symbolic | 100.0% | 100.0% | 1.00 | 100.0% |
| bisector_complete | 2 | direct | 100.0% | 100.0% | 1.00 | 100.0% |
| bisector_complete | 2 | random | 10.9% | 10.9% | 1.93 | 10.9% |
| scalene_bisector | 2 | vector | 100.0% | 100.0% | 1.00 | 0.0% |
| kite | 2 | vector | 100.0% | 100.0% | 1.00 | 0.0% |

## Richiamo su tre figure nuove

La misura distingue una selezione univoca dalla presenza fra i primi. Nel caso ambiguo le due figure con premesse incomplete sono indistinguibili dai ruoli forniti. Una parità fra loro è l’esito prudente.

| Dati | Metodo | Isoscele unico primo | Isoscele fra i primi | Primi a pari merito, media |
|---|---|---:|---:|---:|
| complete | vector | 100.0% | 100.0% | 1.00 |
| complete | vector_flat | 100.0% | 100.0% | 1.00 |
| complete | vector_signed | 100.0% | 100.0% | 1.00 |
| complete | vector_evidence | 100.0% | 100.0% | 1.00 |
| complete | symbolic | 100.0% | 100.0% | 1.00 |
| complete | given_support | 100.0% | 100.0% | 1.00 |
| complete | frozen | 0.0% | 100.0% | 3.00 |
| partial | vector | 31.2% | 31.2% | 1.69 |
| partial | vector_flat | 43.8% | 43.8% | 1.56 |
| partial | vector_signed | 100.0% | 100.0% | 1.00 |
| partial | vector_evidence | 100.0% | 100.0% | 1.00 |
| partial | symbolic | 100.0% | 100.0% | 1.00 |
| partial | given_support | 0.0% | 100.0% | 3.00 |
| partial | frozen | 0.0% | 100.0% | 3.00 |
| ambiguous | vector | 0.0% | 31.2% | 1.31 |
| ambiguous | vector_flat | 0.0% | 43.8% | 1.44 |
| ambiguous | vector_signed | 0.0% | 100.0% | 2.00 |
| ambiguous | vector_evidence | 0.0% | 100.0% | 2.00 |
| ambiguous | symbolic | 0.0% | 100.0% | 2.00 |
| ambiguous | given_support | 0.0% | 100.0% | 3.00 |
| ambiguous | frozen | 0.0% | 100.0% | 3.00 |

## Interferenza fra appartenenze

Recupero di tutti i ruoli di CD fra i primi k indirizzi, con k pari al numero reale di ruoli. Il test conosce k solo per misurare il recupero. Le appartenenze aggiuntive sono sintetiche.

| Dimensioni | Appartenenze aggiunte | Recupero completo |
|---:|---:|---:|
| 512 | 0 | 100.0% |
| 512 | 4 | 100.0% |
| 512 | 16 | 0.0% |
| 512 | 64 | 0.0% |
| 2048 | 0 | 100.0% |
| 2048 | 4 | 100.0% |
| 2048 | 16 | 62.5% |
| 2048 | 64 | 0.0% |
| 8192 | 0 | 100.0% |
| 8192 | 4 | 100.0% |
| 8192 | 16 | 100.0% |
| 8192 | 64 | 50.0% |

## Come interpretare le prove

Il gruppo in D viene composto solo quando il sistema apre un raggio. La scelta di cercare lo stesso ruolo e la regola di composizione locale sono esplicite. Un percorso diretto lungo il segmento e un indice simbolico offrono controlli forti. Il vantaggio rispetto alla memoria congelata da solo non stabilisce una superiorità dei vettori.

Il controllo scaleno può produrre una domanda falsa. Il quadrilatero a forma di aquilone (kite) permette un collegamento fra angoli senza produrre un angolo piatto. In entrambi i casi il controllo specifico per mediana e altezza non autorizza il consolidamento.

Nel trasferimento il codice confronta i ruoli estratti prima della verifica con quelli disponibili in figure nuove. Il controllo vector_flat mantiene la stessa struttura di vector_signed e assegna codici indipendenti a uguaglianza e disuguaglianza. Il metodo vector_signed associa codici opposti e omette i campi ignoti. Il metodo vector_evidence aggiunge alla somiglianza un confronto esplicito fra premesse assenti e contrarie. Entrambe le varianti sono esplorative e sono state introdotte dopo i primi controlli. Le figure rinominate possono avere identica descrizione astratta. I seed misurano la variabilità della codifica e non sono nuove proposizioni.

Il controllo finale è specifico per la costruzione SAS qui studiata. Non viene eseguito un dimostratore generale. Pesi e soglie sono dichiarati nel [protocollo](../README.md).
