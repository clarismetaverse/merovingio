# Panoptikon v0.12 · Dopo il triangolo inscritto

[Rapporto](results/REPORT.md) · [Esploratore da scaricare e aprire nel browser](results/explore.html) · [Tracce](results/traces.json) · [Semi](results/seeds.csv) · [Catalogo](results/catalog.csv)

## Domanda

Dopo un triangolo inscritto, un focus lato–angolo–lato (LAL) orienta l'attenzione anche verso disposizioni mai osservate? Qui LAL significa due bracci e un vertice comune. Nessuna uguaglianza è richiesta. Il modello non applica il criterio di congruenza e non usa JEV.

Il focus è assegnato dall'esterno. Il simulatore fornisce incidenze astratte, senza coordinate o immagini. Non rileva da solo quali punti guardare. Riceve identificativi nuovi nelle sonde, tipi di oggetti e punti incidenti. Non riceve nomi come corda, raggio, triangolo inscritto o obiettivi dimostrativi. La scelta delle sonde appartiene alla valutazione. Nessuna sonda aggiorna la memoria.

## Sequenza

1. Due segmenti con vertice comune.
2. Chiusura del triangolo. Riferimento prima dell'esperienza.
3. Una curva passa per i tre punti (inscribed). La lettura dei lati come corde è lasciata implicita.
4. Si segna il centro. Essendo esterno al focus, non aggiunge informazioni e si salta l'aggiornamento.
5. Tre segmenti dal centro ai vertici. Il modello vede solo i contatti con i punti focali. Non può capire che quei segmenti condividono il centro.
6. Si tolgono il terzo lato e i segmenti interni. Da qui la configurazione aperta è esperienza diretta.
7. Si torna ai soli due bracci, aggiornando ancora la memoria.

L'effetto principale è la differenza tra le fasi 2 e 3. Nelle storie di controllo, la fase 3 presenta le curve di A (matched), quelle di B (split), una curva disgiunta che equivale a ripetere il triangolo (detached), oppure sospende ogni apprendimento successivo alla chiusura (frozen). Il punto interno nelle varianti di controllo è un semplice marcatore.

## Una memoria, quattro letture dei contatti

Ogni oggetto viene proiettato sul vertice v e sui due estremi intercambiabili e. Un segmento del focus produce 0/ev. Una curva sui tre punti produce 1/eev. Sono descrizioni generate per qualsiasi oggetto. La possibilità di rappresentare la tripla è già nella codifica. Le incidenze mancanti sono ignorate. Gli identificativi di tipo distinguono segmenti (0), curve (1), marcatori (2) e una classe mai vista (3).

- **whole** registra per ogni oggetto l'insieme completo dei ruoli toccati.
- **parts** aggiunge tutti i sottoinsiemi non vuoti con molteplicità. Variante esplorativa introdotta dopo il primo risultato sulla coppia parziale. Include esplicitamente le parti, senza regole dedicate alle corde.
- **pairs** si ferma a singoli e coppie.
- **contacts** conserva solo i singoli.

Nel vettoriale il legame XOR tra tipo e ruoli genera un vettore bipolare casuale. Il Generic Space è la somma delle osservazioni normalizzate. Il coseno con una sonda misura affinità, senza soglia e senza interpretazione probabilistica. Il calcolo usa i prodotti scalari tra vettori elementari per efficienza. Un test indipendente materializza la somma densa. Le 24 inizializzazioni da 0 a 23 misurano il rumore dei codici, non sono 24 esperienze geometriche indipendenti.

Il simbolico compositivo (symbolic) usa gli stessi conteggi, la stessa normalizzazione e lo stesso coseno con corrispondenze esatte fra simboli. È equivalente a una base ortogonale. È quindi prevedibile che il vettore casuale ad alta dimensione ne approssimi i risultati. Il controllo exact verifica solo se tutto il pacchetto è già stato visto. I tre metodi non rappresentano l'intera classe dei modelli vettoriali o simbolici.

## Come leggere la prova

In A (joint) una curva passa per tutti e tre i punti e altre tre ne toccano uno ciascuna. In B (split) tre curve coprono le tre coppie e la quarta è disgiunta. Entrambe le figure sono prive del terzo lato. Ogni punto tocca due curve e ogni coppia ne condivide una. I pacchetti troncati alle coppie sono identici. Con i gruppi interi le norme differiscono già prima dell'esperienza, perciò riportiamo sia lo scarto A meno B sia la sua variazione.

Nel catalogo i bit 1, 2, 4 indicano vertice e due estremi. La maschera 7 indica una curva su tutti e tre. Il trattino indica zero curve. Si enumerano 330 multinsiemi di massimo quattro curve con almeno un contatto ciascuna, si accorpano i pacchetti whole identici e si esaminano separatamente i 70 senza maschera 7. Sono configurazioni combinatorie, anche con ripetizioni, senza verifica di realizzabilità come circonferenze distinte. Ogni configurazione pesa una volta.

Le sonde open e closed sono l'angolo e il triangolo. bare_ring mantiene la curva comune senza terzo lato. partial, ends e single corrispondono alle maschere 3, 6 e 1. double usa 3 e 5. other_kind cambia tipo alla tripla. spokes aggiunge tre segmenti interni ai bracci. new_vertex marca il vertice e pone gli estremi sulla curva. Nessun dato ne certifica la centralità.

## Interpretazione

Con i gruppi interi la tripla resta riconoscibile anche in un contesto aperto. Conservando le parti aumenta l'affinità per un singolo braccio appoggiato alla curva, ma anche per quasi tutte le alternative. La preferenza per A diventa fragile. Il confronto non dimostra un vantaggio esclusivo dei vettori, una scoperta autonoma di categorie geometriche o una regola per scegliere una costruzione. Per verificare la selettività servirebbe una seconda esperienza che renda informativa una particolare partizione, seguita da una prova su figure tenute fuori dall'apprendimento.

## Riproduzione dalla radice del repository

```sh
python -m NMerovingio.experiments.open_directions.benchmark
python -m pytest NMerovingio/experiments/open_directions -q
```

Il generatore usa la libreria standard e il BinaryVSA del progetto. Il file HTML nei risultati funziona offline.
