# Tre obiettivi, stesso workspace e stessa memoria — v0.6

1152 confronti abbinati; 13824 graduatorie principali. Dimensioni [512, 2048, 8192], 16 seed, 8 varianti per ciascuno dei tre casi.
Il confronto principale usa il workspace della bisettrice già costruita. Due controlli usano la mediana dell’isoscele e la bisettrice dello scaleno, mantenendo ciascun workspace fisso fra i suoi tre obiettivi.

## Le tre aperture nel caso principale

| Obiettivo | Relazione focalizzata | Apertura nel blend SAS | Stato iniziale |
|---|---|---|---|
| Dividere la base | AD, DB | Angoli in C ↔ lati opposti AD, DB | Uguaglianza proposta |
| Perpendicolarità | ∠ADC, ∠CDB | Angoli in D ↔ lati AC, BC; partizione dell’angolo piatto | Uguaglianza proposta, perpendicolarità non certificata |
| Dividere l’angolo al vertice | ∠ACD, ∠DCB | Angoli in C ↔ lati AD, DB, con fuoco sugli angoli | Uguaglianza già fornita dalla bisettrice: riattivazione |

## Confronto principale a 8192 dimensioni

“Solo bersaglio” richiede che tutti i candidati primi focalizzino il gruppo richiesto. Le parità non vengono risolte tramite ordine o annotazioni di valutazione.

| Obiettivo | Condizione | Solo bersaglio | Fuochi primi, media | Candidati primi, media | Binding SAS originale |
|---|---|---:|---:|---:|---:|
| divisione_base | full | 100.0% | 1.0 | 1.0 | 100.0% |
| divisione_base | without_goal | 0.0% | 3.0 | 4.0 | 100.0% |
| divisione_base | goal_only | 100.0% | 1.0 | 432.0 | 0.0% |
| divisione_base | without_history | 100.0% | 1.0 | 1.0 | 100.0% |
| perpendicolarita | full | 100.0% | 1.0 | 1.0 | 100.0% |
| perpendicolarita | without_goal | 0.0% | 3.0 | 4.0 | 100.0% |
| perpendicolarita | goal_only | 100.0% | 1.0 | 432.0 | 0.0% |
| perpendicolarita | without_history | 100.0% | 1.0 | 1.0 | 100.0% |
| divisione_angolo_vertice | full | 100.0% | 1.0 | 1.0 | 100.0% |
| divisione_angolo_vertice | without_goal | 0.0% | 3.0 | 4.0 | 100.0% |
| divisione_angolo_vertice | goal_only | 100.0% | 1.0 | 432.0 | 0.0% |
| divisione_angolo_vertice | without_history | 100.0% | 1.0 | 1.0 | 100.0% |

## Intervento abbinato e pesi

- `bisector_complete`: tre fuochi distinti in 100.0%; stesso binding di origine nei tre obiettivi in 100.0%; graduatoria senza obiettivo invariata in 100.0%.
- `median_transfer`: tre fuochi distinti in 100.0%; stesso binding di origine nei tre obiettivi in 100.0%; graduatoria senza obiettivo invariata in 100.0%.
- `scalene_bisector`: tre fuochi distinti in 100.0%; stesso binding di origine nei tre obiettivi in 100.0%; graduatoria senza obiettivo invariata in 100.0%.
- Peso obiettivo `0.25`: fuoco esclusivo sul bersaglio in 100.0% nel caso principale.
- Peso obiettivo `0.5`: fuoco esclusivo sul bersaglio in 100.0% nel caso principale.
- Peso obiettivo `0.75`: fuoco esclusivo sul bersaglio in 100.0% nel caso principale.

Tutti i confronti verificano che hash del workspace e memoria dei Generic Spaces restino identici prima e dopo l’intervento sugli obiettivi.

## Controlli geometrici

| Caso | Obiettivo | Solo bersaglio, modello completo | Candidati primi, media |
|---|---|---:|---:|
| median_transfer | divisione_base | 100.0% | 2.0 |
| median_transfer | perpendicolarita | 100.0% | 2.0 |
| median_transfer | divisione_angolo_vertice | 100.0% | 2.0 |
| scalene_bisector | divisione_base | 100.0% | 1.0 |
| scalene_bisector | perpendicolarita | 100.0% | 1.0 |
| scalene_bisector | divisione_angolo_vertice | 100.0% | 1.0 |

## Interpretazione e limiti

Il risultato riguarda l’orientamento dell’attenzione dentro strutture già rappresentate. Nel caso principale può restare attivo lo stesso SAS con lato comune mentre cambia il sottogruppo aperto. Non occorre riscrivere il binding di origine per cambiare fuoco.

La condizione goal_only verifica che riconoscere il gruppo richiesto è più semplice che scegliere anche il blend e la corrispondenza utili. Il caso without_goal verifica il contributo causale del vettore obiettivo alla selezione del fuoco.

La semantica degli obiettivi e la grammatica delle partizioni sono esplicite: il sistema riceve operazione e oggetto intero, senza i due elementi di risposta, e genera i candidati prima di ricevere l’obiettivo. L’interpretazione della perpendicolarità attraverso due angoli adiacenti di un angolo piatto è fornita dall’architettura. Il suo apprendimento non è oggetto di questa prova.

Ogni candidato espone una descrizione del compito che quella partizione permette di esplorare. Un indirizzo corrispondente all’obiettivo ha quindi la stessa codifica: un alto risultato di indirizzamento è atteso e non dimostra ragionamento geometrico autonomo, superiorità sui simboli o scoperta di nuove costruzioni.

La storia attiva resta fissa e tutte e tre le partizioni del caso principale provengono dallo stesso evento. L’ablazione without_history misura questo limite: qui la genealogia non offre una distinzione aggiuntiva fra i tre fuochi. Il suo vantaggio richiederebbe una prova con costruzioni concorrenti.

L’uguaglianza degli angoli al vertice è già una premessa nel workspace della bisettrice. Il relativo risultato è una riattivazione, non una nuova dimostrazione. Nel workspace della mediana la divisione della base è già nota e le relazioni angolari restano proposte.

Nello scaleno il sistema può focalizzare la divisione della base o la perpendicolarità anche quando quelle proprietà sono false. Attenzione pertinente e verità della relazione sono misure separate. Nessuna relazione viene certificata o aggiunta alle premesse.

La memoria iniziale contiene gli stessi quattro blend della v0.5, forniti esplicitamente. I pesi sono scelti a mano e i punteggi non sono probabilità calibrate. Il benchmark varia seed e figure entro tre famiglie; non esegue migliaia di dimostrazioni indipendenti.

## Provenienza

Memoria dei Generic Spaces: `576c1e3ff6647011de951af98045a092f77d61b363e2d0f430035474899720db`.

- `vector_goals/attention.py`: `ca259a4f85ce8a62d54ca7feb647fbbcbf0480cc14cd1c231e77b7c3653e1cd2`
- `vector_goals/protocol.py`: `82e5779176be68e9b6a14d3fa87c06b4016953465ba1325e1876379845d0014d`
- `vector_goals/benchmark.py`: `70a5f77c41b35fa411352e2cfd61ac9ad3d5051e0ec50d2406db6364677f0cfd`
- `vector_blends/memory.py`: `9ca2400dfbf99ebb4590eaec4202de28cd27fc17a96d3f9855df0a88d741d89c`
- `vector_blends/engine.py`: `b9f6bfb41390cfe58a00a79c5ea9beb92f192fde0c4ae1060f2ff17d1bcbc8d9`
- `vector_blends/workspace.py`: `d0891a988b7fdbc598b593b14d6202d6de0317860ec329cfefd28d3b645de2f1`
- `vector_blends/scenes.py`: `f713c47cd01b19fa9c02f752e297568e6b589f1d6661f0b38265f14b19ed3bf3`
- `vector_composition/core.py`: `788a8d8966796f84a71f9a68fced446c9154ffe00de5ac85b0a064fb88a77e1b`
