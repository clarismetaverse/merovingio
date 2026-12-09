# Composizione vettoriale dei Generic Spaces — esperimento v0.4

Primo prototipo eseguibile della proposta vettoriale: ricavare raggruppamenti locali dalla costruzione, codificarne i ruoli, confrontarli, comporre una corrispondenza e riaprirne le parti. Si concentra sulla prosecuzione cognitiva fra le partizioni angolari in C e D della [specifica v0.3](../../docs/Merovingio_Panoptikon_Fondamenti_v0_3.md). Non implementa ancora la scelta iniziale della costruzione, l'intera dimostrazione di I.10 o un agente Jev.

## Esecuzione

Dalla radice del repository, con Python 3.10 o successivo; il benchmark usa solo la libreria standard:

```sh
python NMerovingio/experiments/vector_composition/benchmark.py --dimensions 128 512 2048 8192 --seeds 32 --output NMerovingio/experiments/vector_composition/results
```

Per i test, installare le dipendenze in un ambiente Python dedicato:

```sh
python -m pip install -r NMerovingio/experiments/vector_composition/requirements-test.txt
python -m pytest NMerovingio/tests NMerovingio/experiments/vector_composition -q
```

Esecuzione registrata con Python 3.14.6: **48 test superati**, inclusi quelli del reasoner e del grafo già presenti. [Rapporto](results/REPORT.md) e [dati completi](results/results.json) includono gli hash del codice del benchmark. Le 3.072 righe rappresentano 6 casi × 4 condizioni × 4 dimensioni × 32 seed di codifica: non sono 3.072 problemi geometrici indipendenti.

## Unità e operazioni

L'unità conserva due viste complementari:

- **Struttura:** ruoli `whole`, `boundary`, `center`, `partitioner`, `parts`, `part_count`, con riempimenti astratti quali `angle`, `ray_pair`, `point`, `ray`, `angular_sectors`, `2`.
- **Istanza:** riferimenti precisi agli elementi del workspace, parti e origine della costruzione. CD con origine C e DC con origine D restano distinti.

La rappresentazione usa vettori binari ad alta dimensione, con atomi pseudocasuali riproducibili dal seed. Il binding ruolo–riempimento è XOR; la sovrapposizione è un voto di maggioranza per coordinata; la somiglianza deriva dalla distanza di Hamming. Applicare nuovamente XOR con un ruolo produce una sonda rumorosa, recuperata confrontandola con il vocabolario dei riempimenti primitivi.

In forma compatta:

```text
group_structure = majority(bind(role_i, filler_i))
group_instance  = majority(bind(structure_view, group_structure),
                           bind(instance_view, concrete_role_bindings))
alignment      = majority(bind(source_role, source_instance),
                           bind(target_role, target_instance))
```

La sovrapposizione perde informazione: non è una serializzazione invertibile. Il recupero dei figli usa i due vettori figli come memoria di confronto; il recupero dei ruoli usa un vocabolario finito. I riferimenti esatti rimangono nel grafo e nella traccia JSON.

## Dal workspace alla nuova domanda

1. Una grammatica percettiva dichiarata estrae i settori angolari non riflessi delimitati dai raggi incidenti e individua i raggi interni. I settori consecutivi diventano le parti. Le coordinate servono a ordinare i raggi, non a riconoscere uguaglianze metriche.
2. Il fuoco iniziale è fornito: l'angolo al vertice C diviso da CD. Il confronto non deve scoprire autonomamente il fuoco o inventare la bisettrice.
3. I candidati sono i raggruppamenti estratti dal workspace, compreso un secondo triangolo con una costruzione indipendente. Il rango combina `0.8 × somiglianza strutturale + 0.2 × somiglianza della genealogia`. I pesi sono scelti a mano; i punteggi non sono probabilità calibrate.
4. Dopo la selezione, i ruoli comuni producono una proposta di allineamento e una nuova composizione vettoriale. La mappa esplicita dei ruoli è materializzata confrontando i dizionari strutturali: non si sostiene che sia appresa o interamente decodificata dal vettore.
5. Nell'esempio isoscele, la relazione nota dalla costruzione della bisettrice — uguaglianza delle due parti in C — viene fornita **solo dopo il ranking**. La corrispondenza la proietta in una domanda sulle parti in D, con stato `question_not_fact`. Non viene asserita un'uguaglianza fra angoli di vertici diversi.

Non c'è un Generic Space completo C–D nella memoria dei prototipi, né un percorso di prova passato al selettore. Ci sono però primitive, ruoli e regole di raggruppamento progettati esplicitamente. Il risultato è un primo meccanismo di composizione, non un'architettura cognitiva completa.

## Confronti e controlli

| Condizione | Funzione |
|---|---|
| `bound_vectors` | Codifica vettoriale con binding e genealogia. |
| `unbound_bag` | Stessi riempimenti senza ruoli; rende indistinguibile una loro permutazione. |
| `no_genealogy` | Binding conservato, senza contributo della storia della costruzione. |
| `symbolic_features` | Riferimento simbolico: accordo esatto fra attributi e sovrapposizione fra eventi, con gli stessi pesi. |

I sei casi sono: isoscele; rinominazione con rotazione e riflessione; scaleno con vera bisettrice; isoscele con ceviana arbitraria; rimozione di CD mantenendo il fuoco precedente come memoria; intervento sull'annotazione genealogica del gruppo in D, a geometria invariata. L'ultimo è un intervento sulla rappresentazione, non una nuova scena fisica.

Ogni caso include anche un controllo sintetico con `whole` e `partitioner` scambiati. È una corruzione della rappresentazione, non un raggruppamento geometricamente realizzato. I bersagli per la valutazione restano esterni al ranker. Le parità contano come parità, senza usare i nomi dei punti o l'ordine della lista per assegnare successi.

## Che cosa mostrano i risultati

Nel caso isoscele, a 8.192 dimensioni e su 32 seed, il sistema seleziona D senza parità e recupera i sei ruoli nel 100% delle prove. Senza binding resta una parità con il controllo dai ruoli scambiati; senza genealogia restano tre analoghi strutturali alla pari. A 128 dimensioni il recupero dei ruoli è circa il 90%, pur conservando la selezione di D: la compressione ha un costo misurabile.

**Anche il confronto simbolico seleziona D nel 100% delle prove.** Questo test non dimostra un vantaggio dei vettori rispetto al grafo. Mostra che una codifica composizionale può conservare la struttura necessaria al recupero e sostenere un primo livello di composizione e apertura.

Con genealogie indipendenti, il rumore di codifica può rompere arbitrariamente una parità: nel caso `alternative_target_event`, a 8.192 dimensioni, D risulta unico primo in 15 seed su 32. Questa preferenza non indica una maggiore plausibilità cognitiva. Il sistema non implementa ancora una soglia di astensione o una stima dell'incertezza.

Scaleno e ceviana arbitraria conservano l'analogia strutturale: questo è compatibile con la generazione di una domanda, ma non autorizza a concludere uguaglianza delle parti o perpendicolarità. Il prototipo non certifica alcuna relazione e non ha un verificatore formale integrato. La mancata certificazione è un confine progettuale, non un successo di theorem proving.

Il passo successivo sperimentale sarebbe variare ricchezza, rumore e profondità dei raggruppamenti, confrontando recupero, apertura e stabilità con la stessa alternativa simbolica; quindi verificare se i vettori portino un vantaggio operativo nella dinamica cognitiva, oltre a ricodificare gli attributi.

## Riferimenti

- [Rassegna delle Vector Symbolic Architectures](https://arxiv.org/abs/2111.06077), per il quadro generale delle rappresentazioni distribuite composizionali.
- [Plate, Holographic Reduced Representations](https://pages.ucsd.edu/~msereno/170/readings/06-Holographic.pdf), come riferimento alla composizione e al recupero distribuiti. Questo prototipo usa XOR e maggioranza binaria, non la convoluzione delle HRR.

Il codice non contiene apprendimento, chiamate a modelli o evidenze di validità psicologica.
