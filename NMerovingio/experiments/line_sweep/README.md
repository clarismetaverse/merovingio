# Panoptikon v0.9 · Dalle rette incidenti al parallelogramma

Quanto presto una figura richiama due sistemi di parallele? Che cosa cambia se una quinta retta offre un raggruppamento concorrente? Confrontiamo tre letture degli stessi incroci. L’esperimento funziona localmente, senza JEV o servizi esterni.

[Apri la vista interattiva dopo averla scaricata](results/explore.html) · [Leggi i risultati](results/REPORT.md) · [Segui cinque tracce](results/traces.json)

## Come esplorare la costruzione

1. **Incidenza.** Fai ruotare q da entrambi i lati dello zero. Il punto O si allontana, esce dalla finestra e riappare dall’altra parte. Guarda l’ascissa di O. Per rette quasi parallele l’intersezione esiste ancora, anche se non si vede.
2. **Una trasversale.** Aggiungi u. Il confronto riguarda gli angoli corrispondenti agli incroci A e D. Porta a zero lo scarto fra p e q. Se sei partito da un angolo ampio, questo passaggio restringe l’intervallo a circa ±13,5°.
3. **Due trasversali.** Aggiungi v e prova «Quasi parallele». Prima osserva p e q tagliate da u e v. Poi rileggi la stessa figura considerando u e v come supporti e p e q come trasversali. Il punteggio complessivo segue la più debole delle due letture. Porta a zero anche lo scarto fra u e v e continua oltre lo zero.
4. **Diagonale.** Traccia AC. I due colori sugli archi distinguono le coppie di angoli interni. AC appartiene contemporaneamente alle due famiglie come trasversale e ai due triangoli come lato comune. Scosta di poco una sola retta e osserva quale coppia rimane uguale.

Il percorso riprende le ipotesi dei [Run 18A](../../TRIANGLE_MULTIAGENT_DOUBLE_TRANSVERSAL_TO_PARALLELOGRAM_ZERO_RUN_18A.md), [18B](../../TRIANGLE_MULTIAGENT_PARALLELOGRAM_TO_COUPLED_TRANSVERSALS_RUN_18B.md) e [19](../../TRIANGLE_MULTIAGENT_PARALLELOGRAM_INTO_ASA_FAMILY_RUN_19.md). I tre testi descrivevano esperimenti concettuali. Qui si esegue un confronto numerico circoscritto alla costruzione e al richiamo.

## Dal grafo al Generic Space

Con due rette incidenti si osserva una sola partizione locale, con coppie di angoli adiacenti e opposti al vertice. In assenza di un secondo incrocio non si assegna alcun punteggio di corrispondenza. Le relazioni geometriche di riferimento si trovano in [I.13](https://mathcs.clarku.edu/~djoyce/java/elements/bookI/propI13.html) e [I.15](https://mathcs.clarku.edu/~djoyce/java/elements/bookI/propI15.html).

L’unità memorizzabile è una coppia di supporti insieme alla lista delle trasversali che li tagliano in punti distinti. A ciascuna trasversale si lega una lettura angolare su ciascun supporto. Per ogni incrocio si osserva l’angolo orientato fra rette, modulo 180°. La misura inversa è il suo supplementare. Un incrocio fornisce un solo dato indipendente.

| Passaggio | Supporti | Trasversali | Risultato osservabile |
|---|---|---|---|
| Prima lettura | p, q | u | Due valori angolari nel ruolo u |
| Secondo taglio | p, q | u, v | Due coppie di valori, ciascuna con la sua provenienza |
| Rilettura | u, v | p, q | Gli stessi quattro incroci in ruoli invertiti |
| Composizione | Entrambe le coppie | Ruoli reciproci | Due punteggi per le stesse quattro rette |
| Verifica successiva | p, q e u, v | AC | Due coppie di angoli interni e un lato comune |

I criteri di parallelismo e le conseguenze del parallelismo sono direzioni diverse del ragionamento geometrico. Si vedano [I.27](https://mathcs.clarku.edu/~djoyce/java/elements/bookI/propI27.html), [I.28](https://mathcs.clarku.edu/~djoyce/java/elements/bookI/propI28.html) e [I.29](https://mathcs.clarku.edu/~djoyce/java/elements/bookI/propI29.html). La diagonale rende visibile il passaggio ad angolo–lato–angolo di [I.26](https://mathcs.clarku.edu/~djoyce/java/elements/bookI/propI26.html) e [I.34](https://mathcs.clarku.edu/~djoyce/java/elements/bookI/propI34.html). In questa versione AC viene aggiunta a valle della valutazione. Non dimostriamo automaticamente I.34.

## Quali informazioni entrano nel confronto

[geometry.py](geometry.py) costruisce le rette con coordinate razionali. A è (0, 0), B è (4, 0) e D è (0,65, 2,4) in notazione decimale italiana. La retta p passa per A e B. q ruota intorno a D con pendenza s/100. u passa per A e D. La direzione di v, che ruota intorno a B, è AD più t/100 volte AD ruotato di 90° in senso orario. C è l’intersezione di q e v. Gli scarti orientati sono arctan(s/100) e −arctan(t/100).

La prima vista copre 301 inclinazioni di q. La seconda usa 49 valori. Per la griglia completa s e t variano indipendentemente da −24 a 24 per passi interi. La finestra osservata copre da −2 a 7 sulle ascisse e da −3 a 5 sulle ordinate. Con quattro rette, le 2.401 configurazioni della griglia presentano tutte gli stessi quattro incroci nella finestra. L’assenza di un punto d’incontro nel campo visivo non identifica il parallelismo.

[model.py](model.py) riceve identificatori delle rette e degli incroci e letture angolari arrotondate a un decimo di grado. Non ha accesso alle pendenze generatrici, al nome della figura, al risultato atteso, alla diagonale o ai punti di incontro fuori campo. Enumera coppie di supporti con uno o due tagli. Compone due gruppi solo se i ruoli si scambiano sulle stesse quattro identità e gli incroci sono distinti.

Il controllo geometrico calcola a parte il determinante delle direzioni di ciascuna coppia. Verifica anche che le diagonali abbiano lo stesso punto medio esattamente quando entrambe le coppie sono parallele. Il nome «parallelogramma» nella vista interattiva viene da questo controllo.

## Tre rappresentazioni e un controllo

- **Simbolico esatto.** Per ciascuna trasversale l’uguaglianza dei due valori arrotondati vale 1 e la differenza vale 0. Si prende la media sui ruoli. La precisione dipende quindi dalla risoluzione delle osservazioni. Il certificatore usa invece il calcolo razionale originario.
- **Simbolico graduato.** Alla distanza angolare circolare δ si assegna max(0, 1 − δ/12°). Si prende la media sui ruoli corrispondenti.
- **Vettori.** Ogni coordinata bipolare divide il cerchio delle direzioni in intervalli di 12° con una traslazione casuale. Due misure vicine condividono spesso il bit dello stesso intervallo. Con intervalli diversi i bit sono indipendenti in media. I vettori angolari sono legati tramite XOR all’identità della trasversale, sommati per supporto e confrontati tramite coseno. Il calcolo usa i prodotti scalari delle componenti senza costruire esplicitamente le somme. I codici binari vengono dal [nucleo della v0.4](../vector_composition/core.py).
- **Vettori senza ruolo.** Stessa codifica angolare e stessa somma, omettendo il legame con la trasversale.

L’ampiezza di 12° è una scelta sperimentale. Per un ruolo isolato la somiglianza vettoriale attesa è proprio il profilo triangolare del simbolico graduato. Il confronto controlla quindi quanto bene la composizione vettoriale conservi quel comportamento. Non sarebbe corretto attribuire ai vettori tutta la differenza con il simbolico esatto. La decisione congiunta usa il minimo dei due punteggi per evitare che una coppia compensi una lettura debole dell’altra. Le due letture dipendono dagli stessi dati.

La soglia principale è 0,70 come nella [v0.8](../attention_thresholds/README.md). Il rapporto include 0,60 e 0,80. Nel simbolico graduato 0,70 equivale a uno scarto medio di 3,6° per ciascuna lettura se tutte le distanze sono entro 12°. L’anticipo dipende dalla funzione di somiglianza e dalla soglia scelte. Il sistema non apprende la soglia attraversando le figure.

## Come leggere i risultati

La [griglia](results/sweep.json) contiene una sola figura con doppio parallelismo esatto. Il simbolico graduato attiva il gruppo in 169 configurazioni. A 8.192 dimensioni i vettori lo attivano in media in 165,2 e concordano con il graduato nel 99,84% delle decisioni. Quella percentuale include molti casi lontani dalla soglia. L’attivazione esprime la disponibilità a esplorare una relazione, senza trasformarla in premessa.

Per mettere i gruppi in competizione si aggiunge una quinta retta con otto inclinazioni, a partire da (0, −1,5). Per ciascuna si usano 32 varianti con rinomina, rotazione, scala e possibili riflessioni e inversioni delle direzioni. Ogni scena offre tre celle e un unico parallelogramma. Si aggiunge un errore gaussiano a ciascun incrocio prima dell’arrotondamento, con deviazioni standard di 0°, 0,25°, 1° e 3°. Il rumore simula letture locali imprecise, che potrebbero non corrispondere globalmente a una costruzione esatta. Stesse perturbazioni per tutti i metodi. Le varianti non sono 256 famiglie geometriche indipendenti.

Con un solo tentativo si sceglie il punteggio massimo, anche sotto soglia, dividendo il credito per il numero dei primi a pari merito. A 1° di rumore i vettori a 8.192 dimensioni ottengono il 76,32%, il graduato il 75,98% e l’esatto il 34,11%. La differenza fra i primi due è piccola rispetto alla variabilità fra codifiche. Quando la quinta retta è molto vicina, anche i primi due scendono intorno al 52%. Senza rumore tutti e tre identificano la figura corretta nelle prove a 8.192 dimensioni.

Una prova separata scambia fra loro i due angoli di 120 pacchetti sintetici. I vettori con ruoli, come entrambe le rappresentazioni simboliche, preferiscono sempre l’assegnazione originale. Senza binding il confronto finisce sempre in parità. Questo controllo isola il valore di conservare la provenienza delle osservazioni.

**Limite dell’emergenza.** La regola che cerca due letture reciproche è fornita dal programma. Il sistema individua quali elementi possono riempirla e a quali inclinazioni i gruppi si attivano. Non ha inventato il criterio di parallelismo né scoperto da solo l’operatore di composizione. Il percorso è reversibile, senza memoria delle configurazioni precedenti.

## Riproduzione

Dalla radice del repository con Python 3.10 o successivo. Il benchmark usa la libreria standard. Per i test occorre pytest.

```sh
python -m NMerovingio.experiments.line_sweep.benchmark --output NMerovingio/experiments/line_sweep/results
python -m pytest NMerovingio/tests NMerovingio/experiments -q
```

[benchmark.py](benchmark.py) usa 16 seed per ciascuna dimensione 512, 2048 e 8192. La [vista interattiva](results/explore.html) mostra il seed 0 a 8192 dimensioni senza rumore. I [dati completi](results/results.json) conservano le impronte dei sorgenti, gli esiti per seed e i crediti per singola prova appaiata. Le [tracce](results/traces.json) permettono di risalire dagli abbinamenti ai singoli ruoli.
