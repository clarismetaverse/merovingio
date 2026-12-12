# Panoptikon v0.11 · Dai triangoli alla corda

**Quali due segmenti mancanti proporrebbe il Merovingio nella figura di III.3?** La memoria riceve esclusivamente completamenti di triangoli. La prima esposizione al cerchio avviene durante la valutazione. Non ci sono chiamate a JEV, prove formali nel selettore o esempi di completamento su corde in memoria.

[Esplora la figura](results/explore.html) · [Rapporto](results/REPORT.md) · [Dati e classifiche](results/results.json)

## Prova interattiva

Scarica il file HTML e aprilo in un browser. Scegli **Figura iniziale** e poi **Proposta**. Passa da **O punto medio di CD** a **Raggi uguali**. Nel primo caso il confronto simbolico graduato non separa le tre costruzioni su AB con vertice C, D oppure O. Nel secondo OA e OB diventano la prima scelta unica. Prova anche **Due corde, una marcata** e **Due corde marcate**. Con più proposte alla pari puoi selezionarle una per volta.

La [proposizione III.3 di Euclide](https://mathcs.clarku.edu/~djoyce/java/elements/bookIII/propIII3.html) tratta una corda non diametrale AB e una retta per il centro che la interseca in M. Il testo congiunge il centro ai due estremi della corda. Misuriamo questa scelta costruttiva in entrambe le direzioni. In una prova si dà AM = MB, nell’altra si dà la perpendicolarità fra CD e AB. La conclusione resta fuori dagli indizi. Il compito si ferma prima della certificazione.

## Che cosa vede il programma

La [v0.10](../experience_attention/README.md) leggeva ruoli già conosciuti e angoli di identità nuove. Qui introduciamo un selettore sperimentale di coppie di segmenti. Riutilizza i [vettori binari del progetto](../vector_composition/core.py). Le memorie storiche delle prove sulle rette e sui parallelogrammi non sono caricate. I punteggi non sono confrontabili direttamente con quelli della v0.10.

[patterns.py](patterns.py) genera sei schemi di triangolo suddiviso da una ceviana. Tre hanno i lati adiacenti al vertice dichiarati uguali e tre hanno lati disuguali senza contrassegno di uguaglianza. Per ciascuna famiglia la partizione è marcata in tre modi, con metà uguali, con angolo retto o senza ulteriore indicazione. Le istanze sono strutturali. Non si campionano 60 forme geometriche indipendenti.

Si rimuovono a turno tutte le dieci coppie dei cinque segmenti elementari. La memoria conserva 60 descrizioni dei pezzi rimossi nel rispettivo contesto. Il vincolo di uguaglianza dei due lati dell’isoscele resta accessibile anche se i lati sono da costruire. Tre ricordi su 60 contengono proprio i due lati uguali mancanti. Questo favorisce il riconoscimento del completamento e delimita cosa significa trasferimento.

[scenes.py](scenes.py) prepara il test. Le coordinate e le lettere sono conservate per il disegno e la valutazione. Il selettore riceve solo identificatori opachi, tratti rettilinei con punti in ordine, classi di distanze uguali e angoli retti dichiarati. Non legge pixel o coordinate, non conosce il nome della proposizione e non riceve la coppia attesa come azione. Nella condizione con cerchio esplicito, la relazione di equidistanza **include le distanze OA e OB**, insieme a OC, OD e a quelle degli eventuali altri punti della circonferenza. È un’informazione geometrica fornita al test. Il sistema non impara la definizione di cerchio dai triangoli.

Il programma enumera tutte le coppie non ordinate di segmenti non ancora coperti da un tratto. Accetta anche coppie senza punto comune. Nella figura canonica i sei segmenti disponibili danno 15 coppie. La dimensione dell’azione, due segmenti insieme, è stabilita dall’esperimento. La scelta autonoma del numero di segmenti e la ricerca sequenziale restano da verificare.

## Come si sceglie

Per ogni coppia si rilevano sette proprietà binarie, uguali nei due domini.

1. I nuovi segmenti hanno un estremo comune.
2. Gli altri estremi sono già collegati.
3. Per ciascuna nuova connessione esiste già un percorso di due segmenti.
4. Un segmento esistente collega il vertice comune a un punto interno del lato opposto.
5. Le due nuove distanze appartengono alla stessa classe di uguaglianza.
6. Il punto interno divide quel lato in due parti dichiarate uguali.
7. Il segmento interno è marcato perpendicolare al lato.

La prima prova includeva anche le mancate osservazioni come valori coincidenti. Premiava così i completamenti comuni privi di contrassegni. OA e OB arrivavano ultimi nella figura canonica con raggi uguali. Dopo questo risultato abbiamo cambiato la rappresentazione e la regola di punteggio. Il rapporto conserva entrambe le versioni. Questa revisione sul caso studiato rende la prova esplorativa.

Nella seconda lettura si valutano le proprietà positive del candidato rispetto a ogni ricordo. Il simbolico esatto dà un voto se il candidato contiene tutte le proprietà ricordate. Il graduato dà la frazione di proprietà ricordate presenti. I vettori legano con XOR ogni proprietà al valore presente e sommano i codici bipolari. Il punteggio per ricordo è il prodotto scalare delle due somme diviso per la dimensione e il numero di proprietà ricordate. I tre metodi prendono la media sui ricordi. Non usano una soglia di astensione. L’ordine delle proposte a pari punteggio non decide la valutazione.

## Controlli e limiti

- **Grafo e centro.** Il solo grafo, anche con O marcato come punto medio di CD, non rende OA e OB la prima scelta unica. Il descrittore di partizione considera il punto interno del lato opposto. Non valorizza il fatto che il vertice candidato sia esso stesso punto medio di un altro segmento.
- **Controlli sulla memoria.** Senza ricordi tutte le proposte sono pari. Togliendo gli isosceli o cancellando la proprietà dei lati uguali dalla memoria, il simbolico graduato torna alla parità fra tre completamenti. Con vettori finiti una proprietà nuova può produrre somiglianze casuali anche quando è assente dalla memoria. Le relative classifiche sono nei dati completi.
- **Conteggio senza esperienza.** Ordinare per il numero di proprietà positive riesce anche nella figura con raggi uguali e in quella con due corde di cui una marcata. La grammatica fornita basta già a spiegare questi successi. Il ruolo causale dell’esperienza triangolare rimane aperto.
- **Casi contrari.** Con due corde marcate ci sono due proposte equivalenti. Se si sposta artificialmente la classe di uguaglianza dal centro a X, il modello può seguirla. Se manca il centro non si assegna alcun credito. Nella prova senza diametro si eliminano M e la relativa premessa.
- **Stabilità.** La classifica vettoriale usa 16 seed per dimensione. Per ciascun caso si controllano 24 presentazioni, inclusa quella canonica, con rinomina, scala, rotazione, riflessione e variazione della posizione della corda. Si verifica l’identità del multinsieme dei descrittori e del bersaglio prima di riutilizzare il risultato. Non costituiscono campioni indipendenti.

## Riproduzione

Dalla radice del repository con Python 3.10 o successivo. La generazione usa la libreria standard. Per i test serve pytest.

```sh
python -m NMerovingio.experiments.chord_transfer.benchmark --output NMerovingio/experiments/chord_transfer/results
python -m pytest NMerovingio/tests NMerovingio/experiments -q
```

[benchmark.py](benchmark.py) registra nei [risultati](results/results.json) la memoria dei triangoli, le osservazioni, i dati separati del valutatore, i descrittori di ogni proposta, le classifiche della codifica 0 e le misure per seed.
