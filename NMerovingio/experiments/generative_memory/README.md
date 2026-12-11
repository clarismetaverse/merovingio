# Panoptikon v0.7 · Quando un elemento cambia ciò che il sistema esplora

La [v0.6](../vector_goals/README.md) preparava le partizioni prima del confronto fra obiettivi. Qui il sistema riceve la figura intera e l'uguaglianza angolare in C. Costruisce i gruppi locali durante le aperture, aggiorna i vettori degli elementi coinvolti e prova a riutilizzare un episodio verificato su nuove figure.

[Traccia commentata di CD](ESEMPIO.md) · [Risultati](results/REPORT.md) · [Replica con altre codifiche](results_replication/REPORT.md) · [Dati principali](results/results.json)

## Che cosa cambia durante l'esperienza

L'oggetto mantiene un'identità stabile all'interno di un episodio. A ogni appartenenza vengono associati il gruppo, il ruolo, la fonte e lo stato epistemico. Il vettore attivo si ricostruisce dall'identità e da questi contributi a dimensione costante. Le nuove dimensioni di significato sono binding aggiuntivi. I riferimenti esatti rimangono nel registro dell'episodio.

Per ciascuna appartenenza il codice combina con XOR il vettore del gruppo nel suo contesto e quello del ruolo. Il vettore attivo è la maggioranza bit per bit dell'identità, degli indirizzi così prodotti e di una seconda copia di ogni indirizzo legata alla fonte e allo stato. Il richiamo inverso confronta il vettore dell'elemento con tutti gli indirizzi gruppo–ruolo disponibili. I punteggi sono somiglianze di Hamming normalizzate. La soglia di accesso per il trasferimento è 0,15, scelta sperimentalmente e priva di interpretazione probabilistica.

I gruppi osservati, le ipotesi e le relazioni verificate rimangono distinguibili. Si possono ritirare le ipotesi e ricalcolare i vettori. Le registrazioni identiche sono idempotenti. Un salvataggio contiene contesto, seed, dimensione, gruppi e appartenenze. Il ricaricamento ricostruisce anche i vettori senza riaprire la figura.

## Formare un altro Generic Space

1. Il fuoco iniziale viene dalla coppia di angoli adiacenti data come uguale. Dall'incidenza e dall'ordine dei raggi si compone il gruppo in C. Se i segmenti chiudono i due triangoli, il sistema interroga i quattro blend della [v0.5](../vector_blends/README.md) e apre l'opposizione angolo–lato. Il binding locale è proposto dalla grammatica.
2. CD riceve il ruolo di partizionatore nel primo gruppo e quello di lato comune nell'ipotesi di blend. Il sistema interroga i segmenti del grafo attraverso il ruolo di partizionatore appena acquisito. L'elenco iniziale contiene raggi orientati presso vertici con almeno tre vicini. Non contiene partizioni già formate in D.
3. Ogni apertura cerca due settori consecutivi sui lati del raggio selezionato. Il sistema usa ordine, incidenza e collinearità. Non misura l'uguaglianza degli angoli. Un gruppo appena costruito aggiorna i vettori prima della scelta successiva.
4. Se due gruppi usano lo stesso segmento da estremi diversi e condividono l'evento costruttivo, il sistema interseca i loro ruoli astratti. Questo produce un Generic Space con due parti e un partizionatore. Il tipo dell'intero viene mantenuto solo quando coincide. Il nuovo schema viene codificato e riaperto. Se i due ruoli delle parti vengono recuperati, l'uguaglianza nota può essere proiettata come domanda.
5. Il controllo finale separato verifica l'incidenza, la partizione dell'angolo piatto, l'uguaglianza dei lati data e quella degli angoli compresi. Con CD comune, SAS sostiene le uguaglianze della base e degli angoli adiacenti in D. Il controllo registra mediana e altezza nel triangolo specifico. È una verifica locale di questa costruzione, senza motore di prova generale. La domanda non è una premessa del controllo.

Il raggio inverso, la coppia in D e la risposta non sono forniti al selettore. È esplicitamente progettata la scelta di cercare una seconda occorrenza del ruolo di partizionatore. Anche la regola di composizione è fornita. L'esperimento osserva la formazione di nuove istanze e di uno schema per intersezione dei ruoli. L'invenzione autonoma degli operatori resta aperta.

## Confronti nello stesso workspace

Il limite di due aperture vale dopo l'innesco comune. Tutte le condizioni vedono gli stessi raggi, con lo stesso ordine casuale per risolvere eventuali parità. Si confrontano la presenza della coppia corretta in D, la domanda, il numero di aperture e l'esito della verifica.

| Condizione | Come viene scelta l'apertura |
|---|---|
| vector | Il vettore aggiornato di ciascun elemento viene confrontato con l'indirizzo del ruolo nel gruppo iniziale. |
| frozen | Lo stesso confronto usa solo l'identità immutata. Il registro conserva le osservazioni per rendere possibile la composizione e l'ispezione. |
| shuffled | Si spostano ciclicamente le rappresentazioni fra identità distinte, interrompendo l'associazione corretta. |
| symbolic | Un indice esatto consulta le stesse appartenenze del gruppo iniziale. |
| direct | Si segue direttamente lo stesso segmento dall'altro estremo. |
| random | Si visita il primo raggio residuo nell'ordine casuale comune. |

La scena semplice offre cinque aperture possibili. Due costruzioni disconnesse con topologia simile e storia indipendente portano il totale a diciassette. Le prove con bisettrice scalena controllano l'assenza di un'uguaglianza dei lati. Nel deltoide il punto D è oltre la base e la seconda coppia appartiene a un angolo convesso. Il gruppo può formarsi in entrambi i casi. La certificazione specifica di mediana e altezza viene esclusa in entrambi.

Nel caso isoscele con due concorrenti a 8.192 dimensioni il metodo vettoriale ha formato il gruppo in 128 prove su 128, il vettore congelato in 9 su 128. Nella replica i conteggi sono 128 e 18. L'indice simbolico e il percorso diretto raggiungono 128 su 128 in entrambe le serie. Il compito favorisce l'identità del segmento e il confronto congelato la usa solo come codice casuale. Il successo indica che un ruolo scritto nel vettore può orientare concretamente la ricerca. Il controllo diretto mostra quanto sia semplice ottenere lo stesso comportamento in questa scena.

## Che cosa si trasferisce in una figura nuova

Un episodio sorgente separato viene completato e verificato per ogni codifica. Dopo salvataggio e ricaricamento, il ruolo di altezza del segmento consolidato deve essere recuperabile. La descrizione trasferibile viene ricavata dalle appartenenze presenti **prima** dell'esito. I codici puntuali della figura e le conclusioni restano fuori dai campi di confronto. L'episodio verificato offre così un esempio di ruoli che hanno preceduto l'esito. Non vengono addestrati pesi. Il trasferimento riguarda il richiamo di un episodio fra configurazioni simili, senza ricostruzione dell'intera prova.

Per ciascuna prova tre nuove figure hanno nomi e contesti distinti. Si chiede quale segmento esplorare per primo come possibile altezza. La valutazione conosce la geometria generata. Il selettore vede soltanto i ruoli e le premesse disponibili.

- Con dati completi si confrontano un isoscele e due scaleni.
- Con dati parziali si nasconde l'uguaglianza dei lati dell'isoscele. Ai due scaleni rimane la loro disuguaglianza esplicita. Il caso con informazione assente è compatibile con il ricordo e merita esplorazione. L'uguaglianza resta da verificare.
- Nel caso ambiguo si nasconde anche la disuguaglianza di uno scaleno. Due candidati hanno così gli stessi indizi. Il risultato informativo è recuperarli insieme, mantenendo la parità.

| Metodo | Confronto |
|---|---|
| vector | Codifica gerarchica dei ruoli riaperti e similarità del pacchetto completo. |
| vector_flat | Binding dei ruoli con atomi indipendenti e maggioranza. |
| vector_signed | Stessa forma di vector_flat, con codici complementari per uguale e disuguale. Il dato assente non contribuisce. |
| vector_evidence | Media fra similarità gerarchica e accordo con segno sui campi decodificati. È un metodo ibrido. |
| symbolic | Sui campi esatti, ogni accordo vale +1, ogni conflitto −1 e un dato assente 0. Si divide per il numero dei campi di riferimento. |
| given_support | Conta le sole uguaglianze disponibili, senza recuperare l'episodio. |
| frozen | Nessun episodio consolidato da interrogare. Tutti i candidati sono alla pari. |

I metodi vettoriali usano soglia e richiamo inverso per recuperare gli indirizzi. Dai gruppi recuperati leggono i campi del registro esplicito. La trasformazione dei ruoli in campi trasferibili è progettata a mano. Nel caso parziale a 8.192 dimensioni, aggregando le due serie, vector_flat riesce in 16 codifiche su 32 e vector_signed in 32 su 32. Anche il confronto simbolico con segno riesce sempre. La distinzione semantica fra assenza e contraddizione è stata introdotta dopo l'osservazione delle difficoltà del metodo gerarchico. La replica usa nuovi seed della codifica sulle medesime famiglie geometriche. Le otto varianti possono produrre la stessa descrizione astratta e non costituiscono otto conferme indipendenti.

## Capacità e limiti

Il test di interferenza aggiunge a CD 0, 4, 16 o 64 appartenenze sintetiche. Per ogni nuova appartenenza introduce anche un indirizzo concorrente. Conta quante volte tutti i k indirizzi reali si trovano nei primi k, con parità al confine considerata fallimento. Il valore k è noto soltanto per la misura. A 8.192 dimensioni, con 64 ruoli aggiunti, il recupero completo riesce in 14 codifiche su 32 nelle due serie. Questo suggerisce di conservare un registro accessibile e di sperimentare aperture per contesto quando le appartenenze crescono.

## Riproduzione

Dalla radice del repository, con Python 3.10 o successivo e la sola libreria standard per gli esperimenti.

```sh
python -m NMerovingio.experiments.generative_memory.benchmark --output NMerovingio/experiments/generative_memory/results
python -m NMerovingio.experiments.generative_memory.benchmark --output NMerovingio/experiments/generative_memory/results_replication --seed-start 100 --dimensions 8192
```

Per i test si usa la dipendenza pytest indicata nella [v0.4](../vector_composition/requirements-test.txt).

```sh
python -m pytest NMerovingio/tests NMerovingio/experiments -q
```

Le tabelle riportano le medie per condizione. I JSON contengono le singole prove, i seed e gli hash del codice sorgente. La [replica](results_replication/results.json) usa i seed 100–115, la serie principale 0–15. Le tracce dettagliate conservano il primo seed e la prima variante di ogni serie.
