# Memoria vettoriale dei blend SAS — v0.5

3072 prove: 8 casi × 8 varianti geometriche × 16 seed × 3 dimensioni.
Memoria di Generic Spaces esplicita, senza addestramento o chiamate Jev. Ranking esclusivamente vettoriale.

## Attivazione e riapertura a 8192 dimensioni

| Caso | Primi compatibili con bersaglio | Bersaglio nella fascia di attenzione | Recupero segmenti delle istanze |
|---|---:|---:|---:|
| bisector_complete | 100.0% | 100.0% | 100.0% |
| bisector_angle_hidden | 50.0% | 100.0% | 100.0% |
| bisector_side_hidden | 100.0% | 100.0% | 100.0% |
| distinct_equal_sides | 100.0% | 100.0% | 100.0% |
| nonincluded_angle | 100.0% | 100.0% | 100.0% |
| median_transfer | 12.5% | 100.0% | 100.0% |
| circle_radius_transfer | 12.5% | 100.0% | 100.0% |
| scalene_bisector | esplorativo | esplorativo | 100.0% |

## Apertura dei Generic Spaces memorizzati

| Dimensioni | Recupero esatto dei figli dal vettore del genitore |
|---:|---:|
| 512 | 100.0% |
| 2048 | 100.0% |
| 8192 | 100.0% |

## Perturbazione dei bit della memoria

Questo è rumore di codifica, non rumore percettivo o dati geometrici mancanti.

| Dimensioni | Bit invertiti | Richiamo esatto del blend | Recupero figli diretti |
|---:|---:|---:|---:|
| 512 | 0% | 100.0% | 100.0% |
| 512 | 5% | 100.0% | 100.0% |
| 512 | 15% | 100.0% | 100.0% |
| 512 | 30% | 100.0% | 88.4% |
| 2048 | 0% | 100.0% | 100.0% |
| 2048 | 5% | 100.0% | 100.0% |
| 2048 | 15% | 100.0% | 100.0% |
| 2048 | 30% | 100.0% | 100.0% |
| 8192 | 0% | 100.0% | 100.0% |
| 8192 | 5% | 100.0% | 100.0% |
| 8192 | 15% | 100.0% | 100.0% |
| 8192 | 30% | 100.0% | 100.0% |

## Interpretazione e limiti

I primi candidati sono valutati come insieme: una parità fra due assegnazioni corrette non diventa un errore, né viene presentata come una selezione unica. La fascia conserva le attivazioni a distanza al più 2/sqrt(D) dal punteggio massimo; è una scelta euristica, non una probabilità o un intervallo di confidenza.

Quando manca la relazione angolare, SAS e il controllo con angolo non compreso possono restare entrambi attivi. Una piccola differenza fra codifiche non prova che il sistema abbia risolto questa ambiguità. I risultati riportano sia il primo rango sia la fascia, senza eliminare il controllo concorrente.

La memoria contiene SAS, SAS con lato comune e due controlli SSA, composti dagli stessi gruppi di segmenti, angoli e opposizioni. Questi Generic Spaces sono forniti esplicitamente; non sono appresi dall’esperimento. SSA non viene trattato come criterio generale di congruenza.

Le chiusure triangolari, le assegnazioni di ruolo e le incidenze sono proposte da una grammatica esplicita. Le uguaglianze provengono dalle premesse o dall’identità di un oggetto, mai dalla lettura delle coordinate. I vettori selezionano blend e binding e ne guidano l’apertura; il grafo conserva riferimenti esatti e provenienza.

Le domande suggerite attraverso le opposizioni restano ipotesi, anche quando incontrano una disuguaglianza nota nello scaleno. Non è integrato un certificatore. Il numero di certificazioni è zero per progetto e non misura un successo dimostrativo.

Il caso con raggi fornisce già l’uguaglianza derivante dalla costruzione della circonferenza: prova una nuova istanziazione con quella provenienza, non l’apprendimento autonomo del concetto di raggio. Le varianti cambiano forma, nomi, orientamento e scala entro otto famiglie dichiarate; non sono altrettante proposizioni indipendenti.

La riapertura usa memoria di cleanup dei componenti noti, con pulizia fra i livelli. Non è una ricostruzione senza memoria. Gli episodi riaprono segmenti concreti, distinguendo un oggetto condiviso da due oggetti di uguale misura.

Questa versione dà priorità alla rappresentazione vettoriale. Non contiene un nuovo confronto prestazionale con un sistema simbolico e non dimostra che i vettori siano universalmente migliori per il blending.

## Provenienza

- `vector_blends/memory.py`: `9ca2400dfbf99ebb4590eaec4202de28cd27fc17a96d3f9855df0a88d741d89c`
- `vector_blends/workspace.py`: `d0891a988b7fdbc598b593b14d6202d6de0317860ec329cfefd28d3b645de2f1`
- `vector_blends/engine.py`: `b9f6bfb41390cfe58a00a79c5ea9beb92f192fde0c4ae1060f2ff17d1bcbc8d9`
- `vector_blends/scenes.py`: `f713c47cd01b19fa9c02f752e297568e6b589f1d6661f0b38265f14b19ed3bf3`
- `vector_blends/benchmark.py`: `527612fa13644ee83fcabe387d7d12686440b1b219c2b3b1d6101560e75dc06d`
- `vector_composition/core.py`: `788a8d8966796f84a71f9a68fced446c9154ffe00de5ac85b0a064fb88a77e1b`
