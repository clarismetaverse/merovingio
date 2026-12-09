# Generic Spaces come blend vettoriali — Panoptikon v0.5

Questa versione dà priorità alla memoria vettoriale di **SAS**, **SAS con lato comune** e **opposizioni lato–angolo**. L'oggetto ricordato è un Generic Space composto e apribile: gruppi di segmenti, gruppi angolari e legami fra i loro ruoli. La memoria non contiene una dimostrazione completa da riprodurre.

È un esperimento separato: conserva il [prototipo v0.4](../vector_composition/README.md), le [specifiche cognitive v0.3](../../docs/Merovingio_Panoptikon_Fondamenti_v0_3.md), la v0.2 e il reasoner esistente. Non integra ancora Jev, apprendimento o un certificatore formale.

## Il blend ricordato

SAS mette in corrispondenza due organizzazioni nelle quali un angolo è compreso fra due segmenti incidenti. Il ruolo `included` collega lo spazio angolare ai due ruoli `side1` e `side2`. Il Generic Space delle opposizioni permette poi di attraversare l'organizzazione: angolo al vertice ↔ lato di chiusura, angolo al primo estremo ↔ secondo lato, angolo al secondo estremo ↔ primo lato.

Nel caso della bisettrice dell'isoscele, una possibile istanziazione è:

| Ruolo | Primo gruppo | Secondo gruppo |
|---|---|---|
| `side1` | AC | BC |
| `included` | ∠ACD | ∠BCD |
| `side2` | CD | CD |
| `closing` | AD | BD |
| `first_tip` | ∠CAD | ∠CBD |
| `second_tip` | ∠ADC | ∠BDC |

`SAS_shared_side` aggiunge il legame di identità `left.side2=right.side2`: lo stesso oggetto occupa due ruoli. Due segmenti distinti ma uguali mantengono due identificatori diversi. Gli angoli mantengono il proprio vertice: condividere un segmento non rende intercambiabili le origini dei raggi.

La memoria iniziale contiene quattro blend esplicitamente forniti:

- `SAS`;
- `SAS_shared_side`;
- `SSA_nonincluded_control`;
- `SSA_shared_nonincluded_control`.

Gli ultimi due sono Generic Spaces di confronto con un angolo non compreso, non criteri generali di congruenza. Consentono di osservare ambiguità reali quando manca una relazione angolare. I quattro blend condividono sottogruppi di segmenti, angoli e opposizioni nella memoria di recupero. Non sono appresi automaticamente da precedenti prove in questa versione.

La struttura completa è consultabile in [GENERIC_SPACES.json](GENERIC_SPACES.json), esportazione della memoria iniziale definita in `memory.py`. Il suo hash coincide con quello della memoria usata nel benchmark; il file è una vista ispezionabile, non una seconda sorgente di configurazione.

## Rappresentazione vettoriale

`Packet` descrive un gruppo tipizzato con ruoli che contengono elementi primitivi o altri gruppi. La codifica usa vettori binari, XOR per legare ruolo e contenuto, e maggioranza per la sovrapposizione. Prima di ogni binding viene applicata una permutazione invertibile delle coordinate: la nidificazione dei ruoli non si riduce a una combinazione commutativa di etichette.

```text
V(gruppo) = majority[ ruolo ⊕ permutazione(V(contenuto_del_ruolo)) ]

V(SAS) = blend(segment_space, angle_space, opposition_space)
V(SAS_con_S_comune) = blend(segment_space, angle_space,
                            opposition_space, identity_links)
```

Il tipo del gruppo è anch'esso codificato in un ruolo. Il nome `SAS` resta metadato e non viene inserito nel vettore dell'indizio per favorirne il richiamo.

Per aprire un ruolo, il sistema applica XOR, inverte la permutazione e cerca il componente più vicino nella memoria di cleanup. La pulizia fra livelli permette di proseguire all'interno dei sottogruppi. È un recupero approssimato con memoria dei componenti disponibili; non un'inversione esatta della sovrapposizione.

La prova di ricomposizione apre segmenti, angoli e opposizioni da SAS, li ricompone e aggiunge il legame di identità: il vettore risultante richiama `SAS_shared_side`. La composizione dei ruoli è dichiarata; il sistema non inventa autonomamente l'operatore di blending.

## Dal workspace all'esplorazione

1. Una grammatica percettiva estrae cicli triangolari non degeneri e propone le assegnazioni di vertice e lati. Considera anche angoli compresi e non compresi. Questo è il generatore dei binding ipotetici.
2. Le relazioni note vengono dai dati del problema o dall'identità dell'oggetto. Un valore mancante resta assente. Le coordinate servono alla validità della figura, mai a riempire un'uguaglianza nascosta.
3. Ogni binding produce un indizio vettoriale composto. La similarità con i Generic Spaces memorizzati ordina congiuntamente blend e binding. Non c'è un ordinamento simbolico di riserva, né una consultazione di alberi di prova.
4. Vengono conservate le parità e una fascia di attivazioni vicine al massimo. La fascia `2/sqrt(D)` è un'euristica dichiarata, non una probabilità calibrata. La struttura della codifica assegna pesi impliciti ai diversi componenti.
5. L'apertura vettoriale del ricordo recupera i ruoli angolari, le corrispondenze fra segmenti e le opposizioni. Questi contenuti guidano domande su relazioni mancanti nel workspace. Per esempio, gli angoli in C conducono attraverso le opposizioni alla domanda `AD = BD?`.
6. Un vettore episodico combina il Generic Space con le due istanze concrete. Le due aperture di `side2` recuperano lo stesso identificatore nel caso CD comune, e identificatori distinti nel caso di segmenti soltanto uguali.

Le domande hanno stato `question_not_fact`. Un'aspettativa può incontrare una disuguaglianza già nota: la controevidenza resta nella traccia. Non viene promossa in una nuova premessa né certificata. La proposta di uguaglianza attraverso un'opposizione è un operatore esplorativo esplicito, non una regola geometrica universalmente valida.

Il grafo conserva elementi e provenienza esatti; i vettori sostengono selezione, composizione e apertura. In questo esperimento la genealogia viene registrata, ma non aggiunge un punteggio separato al ranking. Il caricamento della memoria iniziale è esplicito; gli episodi sono esportati come tracce, senza consolidamento o apprendimento automatico fra prove.

## Esperimenti e tracciabilità

Otto casi: bisettrice con dati completi; uguaglianza angolare nascosta; uguaglianza dei lati nascosta; segmenti distinti ma uguali; angolo non compreso; mediana dell'isoscele; uguaglianza dei raggi proveniente da una circonferenza; bisettrice dello scaleno con lati dichiarati disuguali.

Il caso con raggi fornisce già l'uguaglianza dei raggi come evidenza costruttiva. Riutilizza la struttura dell'isoscele con una diversa provenienza; non dimostra l'acquisizione autonoma del concetto di raggio o l'intera costruzione euclidea I.12. La mediana e il caso dei raggi ammettono più fuochi utili, in C e D.

Le prove variano forme, nomi, orientamento, riflessione, scala, dimensione del vettore e seed della codifica. Una prova aggiuntiva inverte una quota dei bit per misurare separatamente il richiamo del blend e l'apertura dei suoi figli. Il rumore sui bit non simula direttamente un errore percettivo.

- [Rapporto dei risultati](results/REPORT.md).
- [Dati e tracce completi](results/results.json).
- [Traccia della bisettrice](results/trace_bisector_complete.json).
- [Alternative con angolo nascosto](results/trace_bisector_angle_hidden.json).
- [Traccia della mediana](results/trace_median_transfer.json).

Il benchmark conserva il primo rango e la fascia di attenzione: una preferenza casuale fra codifiche non viene scambiata per la risoluzione di un caso ambiguo. Nei casi con più binding equivalenti la traccia dettagliata è un rappresentante dichiarato; i conteggi delle alternative restano disponibili. I bersagli di valutazione non sono passati al selettore.

## Esecuzione

Dalla radice del repository, con Python 3.10 o successivo; il runtime usa solo la libreria standard:

```sh
python -m NMerovingio.experiments.vector_blends.benchmark --output NMerovingio/experiments/vector_blends/results
```

Valori predefiniti: dimensioni `512 2048 8192`, `16` seed, `8` varianti per caso. Per un'esecuzione più piccola:

```sh
python -m NMerovingio.experiments.vector_blends.benchmark --dimensions 8192 --seeds 2 --variants 2 --output /percorso/risultati
```

Per i test, in un ambiente Python dedicato:

```sh
python -m pip install -r NMerovingio/experiments/vector_composition/requirements-test.txt
python -m pytest NMerovingio/tests NMerovingio/experiments/vector_composition NMerovingio/experiments/vector_blends -q
```

Suite verificata: **72 test**, di cui 24 nuovi. Le dipendenze del codice del benchmark vengono identificate con SHA-256 nel rapporto e nei dati.

L'obiettivo di questa versione è rendere concreta e verificabile la lettura vettoriale dei blend. Non contiene un nuovo confronto prestazionale con un modello simbolico e non attesta superiorità generale dei vettori, validità psicologica o funzionamento di Jev.
