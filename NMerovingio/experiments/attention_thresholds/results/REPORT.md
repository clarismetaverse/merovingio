# Panoptikon v0.8 · Quanto basta per richiamare una Gestalt?

Figura fissa, nessun obiettivo, 512 sottoinsiemi dei nove indizi a ogni tappa. Il confronto principale usa 8192 dimensioni e 16 codifiche. Il riferimento simbolico è deterministico. La soglia è 0.70.

## Indizi necessari per il richiamo

K50 è il numero minimo di indizi a partire dal quale almeno metà delle combinazioni attiva il gruppo, anche a tutti i livelli successivi. Più basso significa più facile da richiamare. I valori vettoriali sono medie dei K50 per codifica. Le tappe si accumulano da sinistra a destra.

| Gruppo | Inizio | I.4 | I.5–6 | I.9–10 | I.11–12 | Simbolico finale |
|---|---:|---:|---:|---:|---:|---:|
| LAL / SAS | 7.00 | 5.00 | 5.00 | 5.00 | 5.00 | 5.00 |
| Opposizione lato–angolo | 7.94 | 5.00 | 5.00 | 5.00 | 5.00 | 5.00 |
| Partizione in C | 8.00 | 8.00 | 8.00 | 5.00 | 5.00 | 5.00 |
| Partizione di AB | 7.94 | 7.94 | 7.94 | 5.00 | 5.00 | 5.00 |
| Perpendicolarità | 7.88 | 7.88 | 7.88 | 7.88 | 5.00 | 5.00 |

## Controlli sulla memoria

Media delle frequenze di attivazione sui dieci livelli di visibilità, con lo stesso peso per ogni livello. Le colonne riguardano lo stato finale. Il richiamo più frequente può essere aspecifico.

| Gruppo | Congelata | Aggiornata | Associazioni ruotate | Uniforme | Senza propagazione |
|---|---:|---:|---:|---:|---:|
| LAL / SAS | 33.3% | 50.0% | 50.2% | 50.0% | 46.6% |
| Opposizione lato–angolo | 25.1% | 50.0% | 50.1% | 50.0% | 48.9% |
| Partizione in C | 25.0% | 50.8% | 51.6% | 50.1% | 49.9% |
| Partizione di AB | 25.2% | 50.0% | 50.6% | 50.2% | 49.8% |
| Perpendicolarità | 25.3% | 50.0% | 52.1% | 50.3% | 49.9% |

## Effetto immediato delle lezioni

Per ciascuna tappa si calcola il cambiamento medio di punteggio sui 512 sottoinsiemi. Si sottrae la variazione dei gruppi estranei da quella dei gruppi menzionati nelle lezioni. Un numero positivo indica un richiamo più selettivo dei gruppi menzionati. È una misura esplorativa aggiunta dopo la prima prova. Non costituisce una validazione indipendente delle etichette.

| Dopo | Aggiornata | Associazioni ruotate | Uniforme | Senza propagazione | Simbolico |
|---|---:|---:|---:|---:|---:|
| I.4 | +0.184 | -0.137 | -0.014 | +0.102 | +0.183 |
| I.5–6 | -0.031 | +0.009 | -0.001 | -0.042 | -0.031 |
| I.9–10 | +0.102 | -0.150 | +0.001 | +0.058 | +0.102 |
| I.11–12 | +0.067 | -0.055 | -0.006 | +0.025 | +0.067 |

## Prova inversa di I.6

Lettura supplementare con lati incidenti e base intera, con o senza la marcatura di uguaglianza degli angoli alla base. La configurazione marcata ripete gli indizi di una lezione. La misura verifica il richiamo del ricordo. Il trasferimento a una prova inedita resta da verificare.

| Punteggio dell’opposizione | Prima | I.4 | I.5–6 | I.9–10 | I.11–12 |
|---|---:|---:|---:|---:|---:|
| Vettori con marcatura | 0.331 | 0.500 | 0.615 | 0.581 | 0.580 |
| Vettori senza marcatura | 0.331 | 0.500 | 0.583 | 0.557 | 0.556 |
| Simbolico con marcatura | 0.333 | 0.503 | 0.618 | 0.584 | 0.582 |
| Simbolico senza marcatura | 0.333 | 0.503 | 0.585 | 0.560 | 0.558 |

## Indizi contrari

Sono incluse solo le 256 combinazioni in cui è visibile l’indizio cambiato. Nello scaleno AC e BC sono disuguali. Nel deltoide i raggi DA e DB non sono opposti. Una domanda può essere richiamata anche se la risposta geometrica è negativa. La differenza fra richiamo sul caso compatibile e sul controllo misura la separazione.

| Figura di controllo | Gruppo | Compatibile, fine | Controllo, fine | Separazione iniziale | Separazione finale |
|---|---|---:|---:|---:|---:|
| Scaleno | LAL / SAS | 68.8% | 6.2% | 31.2% | 62.5% |
| Scaleno | Opposizione lato–angolo | 75.0% | 0.0% | 25.1% | 75.0% |
| Scaleno | Partizione di AB | 50.0% | 50.0% | 0.5% | 0.0% |
| Scaleno | Perpendicolarità | 50.0% | 50.0% | 0.3% | 0.0% |
| Deltoide | Partizione di AB | 75.0% | 0.0% | 25.4% | 75.0% |
| Deltoide | Perpendicolarità | 75.0% | 0.0% | 25.2% | 75.0% |

## Sensibilità alla soglia e confronto simbolico

K50 medio dei cinque gruppi all’inizio e dopo l’ultima tappa.

| Soglia | Vettori, inizio | Vettori, fine | Simbolico, inizio | Simbolico, fine |
|---:|---:|---:|---:|---:|
| 0.60 | 5.22 | 4.29 | 5.00 | 4.40 |
| 0.70 | 7.75 | 5.00 | 7.80 | 5.00 |
| 0.80 | 8.01 | 5.67 | 7.80 | 5.60 |

Accordo sulla decisione di attivazione finale nei 512 sottoinsiemi, mediato su gruppi e codifiche.

- 512 dimensioni, accordo 98.33%.
- 2048 dimensioni, accordo 99.69%.
- 8192 dimensioni, accordo 99.89%.

## Che cosa cambia se guardiamo i settori in D?

I quattro indizi sono i lati AC e BC, la loro uguaglianza, il segmento CD e l’allineamento di A, D e B. Nella seconda vista si aggiungono i settori adiacenti in D. La prima vista è stata scelta dopo la prova per illustrare una progressione particolarmente chiara. Qui si usa la codifica vettoriale con seed 0. Le domande sono predisposte nel vocabolario.

| Dopo | Quattro indizi | Con i settori in D |
|---|---|---|
| inizio | Nessuna | Perpendicolarità |
| I.4 | LAL / SAS, Opposizione lato–angolo | LAL / SAS, Opposizione lato–angolo, Perpendicolarità |
| I.5–6 | LAL / SAS, Opposizione lato–angolo | LAL / SAS, Opposizione lato–angolo, Perpendicolarità |
| I.9–10 | LAL / SAS, Opposizione lato–angolo, Partizione in C, Partizione di AB | LAL / SAS, Opposizione lato–angolo, Partizione in C, Partizione di AB, Perpendicolarità |
| I.11–12 | LAL / SAS, Opposizione lato–angolo, Partizione in C, Partizione di AB, Perpendicolarità | LAL / SAS, Opposizione lato–angolo, Partizione in C, Partizione di AB, Perpendicolarità |

## Limiti di interpretazione

L’aumento di attivazione rispetto alla memoria congelata è favorito dalla regola di aggiornamento, che aggiunge supporto positivo. Le associazioni ruotate e la memoria uniforme aiutano a controllare se l’aumento segue il contenuto delle lezioni. La sola discesa del K50 non dimostra apprendimento selettivo.

Il modello riceve sette episodi annotati e una grammatica percettiva esplicita. Le prove misurano il richiamo di cinque strutture già rappresentabili. Non misurano la scoperta autonoma delle proposizioni né le intenzioni storiche di Euclide. I seed rappresentano codifiche della stessa figura. Le maschere sono sovrapposte e non costituiscono campioni indipendenti.

Il confronto simbolico usa le stesse associazioni e regole di propagazione. Cambia la somiglianza tra ruoli distinti, esattamente nulla nel riferimento simbolico. L’accordo non misura velocità o costo in memoria.

[Protocollo](../README.md) · [Vista interattiva da scaricare](explore.html) · [Dati e maschere](contract.json) · [Profili completi](results.json) · [Traccia](trace.json)
