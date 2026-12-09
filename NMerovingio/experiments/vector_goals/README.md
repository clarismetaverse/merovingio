# Tre obiettivi nello stesso workspace — Panoptikon v0.6

Confronto richiesto: mantenere fissi costruzione, premesse e memoria dei Generic Spaces, cambiando soltanto l'obiettivo fra **divisione della base**, **perpendicolarità** e **divisione dell'angolo al vertice**.

L'esperimento usa la [memoria vettoriale dei blend v0.5](../vector_blends/README.md) senza modificarla. Le versioni precedenti, le specifiche e il reasoner rimangono conservati. Questa versione aggiunge un livello di attenzione orientato all'obiettivo; non costruisce una nuova dimostrazione o un nuovo agente Jev.

## Confronto principale

Il workspace contiene l'isoscele ABC, D sulla base AB e CD già costruita come bisettrice. Le premesse sono AC=BC e ∠ACD=∠DCB. La grammatica percettiva ricava tre partizioni prima di ricevere un obiettivo:

| Partizione | Intero | Parti | Evento generatore |
|---|---|---|---|
| Base | AB | AD, DB | Costruzione CD |
| Angolo al vertice | ∠ACB | ∠ACD, ∠DCB | Costruzione CD |
| Angolo piatto alla base | ∠ADB | ∠ADC, ∠CDB | Costruzione CD |

L'uguaglianza angolare in C è già nota. Se il terzo obiettivo la porta all'attenzione, il risultato viene segnato come **riattivazione di una relazione data**, non come nuova scoperta. Le uguaglianze della base e degli angoli in D restano domande. La perpendicolarità non viene certificata.

## Come entra l'obiettivo

Ogni obiettivo è una composizione vettoriale di operazione e oggetto intero:

```text
base:     equal_partition(segment(A,B))
vertice:  equal_partition(angle(A,C,B))
normale:  perpendicular(segment(C,D), reference=segment(A,B))
```

Le coppie AD/DB e ∠ACD/∠DCB non vengono fornite come risposta al selettore. Il riferimento a C, A, B e, per la perpendicolare, D identifica gli oggetti nominati nel compito. Il nome italiano dell'obiettivo è soltanto metadato: cambiarlo non cambia la codifica o il ranking.

La semantica dei compiti è esplicita, non appresa. Un gruppo con due parti offre l'esplorazione di una partizione in parti uguali. Un angolo piatto articolato da un raggio offre anche l'esplorazione della perpendicolarità attraverso l'uguaglianza dei suoi due angoli adiacenti. Questa corrispondenza viene dichiarata nell'architettura; non è una conclusione già certificata nella figura.

## Memoria, binding e apertura

La memoria contiene gli stessi quattro blend della v0.5: SAS, SAS con lato comune e i due controlli con angolo non compreso. La geometria propone possibili binding; la somiglianza con i vettori della memoria determina il supporto strutturale di ciascuno.

Le opposizioni vengono aperte tramite unbinding e cleanup vettoriale. Il sistema ricava dai componenti decodificati i ruoli angolari e i ruoli dei segmenti opposti. La loro istanziazione può collegarsi alle partizioni del workspace:

- angoli in C ↔ lati opposti AD e DB;
- angoli in D ↔ lati opposti AC e BC;
- angoli in A e B ↔ lato CD condiviso.

La partizione focalizzata può cambiare mentre resta stabile il binding SAS di origine. Nel caso principale questo permette di mantenere la costruzione cognitivamente disponibile e di aprire sottogruppi diversi secondo l'obiettivo.

Il punteggio predefinito è:

```text
attenzione = 0.5 × somiglianza_obiettivo
           + 0.4 × supporto_del_blend
           + 0.1 × somiglianza_storia_attiva
```

Ogni componente è una similarità fra vettori. La storia attiva contiene l'identificatore dell'evento CD e rimane identica nei tre compiti. I pesi sono scelti a mano; i punteggi non sono probabilità calibrate. Una prova di sensibilità varia il peso dell'obiettivo fra 0.25, 0.5 e 0.75, conservando il rapporto 4:1 fra supporto e storia.

Il selettore non contiene rami del tipo «se l'etichetta è divisione della base, scegli quel Generic Space». Il confronto fra descrizione dell'obiettivo e descrizione del compito associato al candidato è però esplicito: trovare un gruppo già rappresentato non equivale a inventarne la struttura.

## Controlli

| Condizione | Componenti utilizzate | Che cosa distingue |
|---|---|---|
| `full` | Obiettivo, blend, storia | Fuoco richiesto con supporto del Generic Space. |
| `without_goal` | Blend e storia | Se il cambio del solo obiettivo causa il cambio di fuoco. |
| `goal_only` | Solo obiettivo | Indirizzamento del gruppo senza selezione della struttura che lo sostiene. |
| `without_history` | Obiettivo e blend | Contributo della storia in questa particolare scena. |

Tutti usano lo stesso insieme di candidati. Le parità restano esplicite; l'esempio dettagliato è un rappresentante dichiarato quando esistono alternative alla pari. L'hash del workspace e della memoria viene verificato prima e dopo ciascuna terna di obiettivi.

Due controlli geometrici ripetono lo stesso intervento abbinato:

- **Mediana dell'isoscele:** sono dati AC=BC e AD=DB, non le uguaglianze angolari. Il compito sulla base riattiva un dato, quelli sugli angoli generano ipotesi.
- **Bisettrice dello scaleno:** l'attenzione può raggiungere un obiettivo geometricamente falso. Questo separa la capacità di focalizzare una relazione dalla sua verità.

Ogni workspace resta fisso fra i propri tre obiettivi. Non vengono aggiunte premesse durante l'esperimento, né viene eseguito un certificatore. Un compito su un oggetto assente può ricevere comunque un candidato vicino, ma viene riportato come `unaddressed_goal`: il prototipo non presenta quel candidato come soluzione.

## Lettura dei risultati

- [Rapporto del confronto](results/REPORT.md).
- [Dati completi](results/results.json).
- [Traccia dei tre obiettivi nel workspace della bisettrice](results/trace_bisector_complete.json).
- [Traccia nel workspace della mediana](results/trace_median_transfer.json).
- [Controllo sullo scaleno](results/trace_scalene_bisector.json).

La misura principale distingue «bersaglio presente fra i primi» da «tutti i primi focalizzano soltanto il bersaglio». Conta separatamente il numero di candidati, il numero di fuochi e il mantenimento del binding SAS originale. Perciò quattro candidati equivalenti distribuiti su tre fuochi non vengono presentati come una selezione unica corretta.

La storia delle tre partizioni è la stessa: questa scena non permette di dimostrare un vantaggio della genealogia nel distinguerle. Servirebbero costruzioni concorrenti. Inoltre, un alto risultato con il solo obiettivo è atteso quando i gruppi sono già individuati e il compito è esplicitamente rappresentato. Il contributo della memoria si valuta nella selezione del blend e del binding, non attribuendo al solo indirizzamento una capacità dimostrativa.

Il confronto misura un primo meccanismo di attenzione condizionata, con gruppi e semantica dei compiti dichiarati. Non dimostra apprendimento autonomo degli obiettivi, scoperta di nuove costruzioni, superiorità sui simboli o generalizzazione cognitiva.

## Riproduzione

Dalla radice del repository, Python 3.10 o successivo; runtime con sola libreria standard:

```sh
python -m NMerovingio.experiments.vector_goals.benchmark --output NMerovingio/experiments/vector_goals/results
```

Valori predefiniti: dimensioni `512 2048 8192`, `16` seed, `8` varianti per ciascuno dei tre casi. Le figure cambiano forma, nomi, orientamento, riflessione e scala; ogni confronto fra obiettivi usa una figura identica. I seed variano la codifica: non sono nuove dimostrazioni.

Per un controllo breve:

```sh
python -m NMerovingio.experiments.vector_goals.benchmark --dimensions 8192 --seeds 2 --variants 2 --output /percorso/risultati
```

Test, con pytest installato nell'ambiente Python dedicato:

```sh
python -m pytest NMerovingio/tests NMerovingio/experiments/vector_composition NMerovingio/experiments/vector_blends NMerovingio/experiments/vector_goals -q
```

Suite verificata: **93 test**, di cui 21 nuovi. Il benchmark registra gli hash del codice importato, del workspace e della memoria dei Generic Spaces.
