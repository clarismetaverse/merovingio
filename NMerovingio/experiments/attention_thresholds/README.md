# Panoptikon v0.8 · Le soglie attentive

**Quanto deve vedere JEV per cominciare a porsi una domanda sulla figura?** Presentiamo lo stesso triangolo prima e dopo sette episodi annotati del libro I. In fase di lettura non indichiamo né una conclusione né una costruzione da selezionare. Misuriamo quali gruppi diventano accessibili spontaneamente nel vocabolario disponibile.

[Rapporto completo](results/REPORT.md) · [Esplora la figura](results/explore.html) · [Traccia dei passaggi](results/trace.json)

## Prova sulla figura

Scarica [explore.html](results/explore.html) e aprilo in un browser. Funziona anche senza rete. Le barre confrontano la codifica vettoriale a 8192 dimensioni con seed 0 e la lettura simbolica. La linea tratteggiata segna la soglia fissa di 0,70. Le caselle stabiliscono cosa viene trasmesso al modello. Il disegno resta visibile come riferimento per il lettore.

1. Sull’isoscele scegli **Quattro indizi** e torna a **Prima delle lezioni**. Sono visibili i lati AC e BC, la loro uguaglianza, CD e l’allineamento di A, D e B.
2. Avanza di tappa in tappa. Con I.4 si aprono LAL e l’opposizione lato–angolo. I.5–6 lascia invariato l’insieme. I.9–10 rende accessibili le partizioni in C e di AB. I.11–12 porta l’attenzione anche sulla perpendicolarità.
3. Torna all’inizio e scegli **Cinque indizi**. Con i settori adiacenti in D la perpendicolarità viene in mente già all’inizio. Il suo prototipo trova direttamente i tre indizi che cerca.
4. Passa allo scaleno. Quando AC ≠ BC, quanto cambia l’attenzione per i due triangoli? Quanto cambia quella per D?

Il caso dei quattro indizi è stato scelto dopo l’esperimento. La sequenza esatta di gruppi compare in **6 combinazioni su 512** nel simbolico e in 5 o 6 per codifica vettoriale a 8192 dimensioni. Solo **4 su 512** la riproducono simultaneamente nel simbolico e in tutte le 16 codifiche. Il controllo si può ripetere con [check_example.py](check_example.py). La sequenza illustra un comportamento possibile. La misura principale considera tutte le combinazioni.

## Che cosa cambia con l’esperienza

Nell’[esperimento v0.7](../generative_memory/README.md) si seguiva la formazione di gruppi nella costruzione. Qui isoliamo il **richiamo**. Tenendo fissi i ruoli A, B, C e D e cinque descrizioni iniziali, possiamo attribuire i cambiamenti alle associazioni memorizzate. Questo esperimento non valuta la scoperta dei ruoli o la formazione di nuove Gestalt.

Il [protocollo](protocol.py) usa il grafo della costruzione, l’ordine dei raggi e le premesse esplicite. C è il vertice e D è il punto di incontro di CD con la base nel caso principale. La figura è un isoscele con bisettrice, affine alla costruzione di I.10. Ogni canale è disponibile, contrario o ignoto. Un canale ignoto viene omesso. Una disuguaglianza esplicita vale −1.

| Indizi | Che cosa è disponibile |
|---|---|
| Struttura | AC e BC, AD e DB, CD, due cicli triangolari, settori adiacenti in C, settori adiacenti in D, allineamento con raggi DA e DB opposti |
| Premesse | Uguaglianza di AC e BC, uguaglianza di ACD e DCB come angoli |
| Relazioni lasciate aperte | Uguaglianza di AD e DB, uguaglianza degli angoli alla base, rettitudine degli angoli in D, congruenza dei triangoli |

Le nove caselle sono descrittori già estratti. Spegnere un canale simula attenzione parziale. Per esempio si può ricordare una partizione anche se il segmento che la genera non è attualmente in primo piano. Alcuni descrittori dipendono dagli stessi elementi geometrici. Non sono nove osservazioni indipendenti né misure di pixel.

Ogni lezione mette in memoria un insieme di ruoli osservati e i gruppi aperti in quell’episodio. I legami contano quante volte due gruppi si sono aperti insieme. Le annotazioni sono scelte del modello. I riferimenti rimandano al testo delle proposizioni nell’edizione di D. E. Joyce.

| Tappa cumulativa | Associazioni annotate |
|---|---|
| Inizio | Cinque prototipi accessibili, nessun episodio |
| [I.4](https://mathcs.clarku.edu/~djoyce/java/elements/bookI/propI4.html) | LAL e opposizione lato–angolo |
| [I.5](https://mathcs.clarku.edu/~djoyce/java/elements/bookI/propI5.html) e [I.6](https://mathcs.clarku.edu/~djoyce/java/elements/bookI/propI6.html) | Dai lati agli angoli alla base e percorso inverso |
| [I.9](https://mathcs.clarku.edu/~djoyce/java/elements/bookI/propI9.html) e [I.10](https://mathcs.clarku.edu/~djoyce/java/elements/bookI/propI10.html) | Partizione dell’angolo, opposizione, lato comune, LAL e partizione della base |
| [I.11](https://mathcs.clarku.edu/~djoyce/java/elements/bookI/propI11.html) e [I.12](https://mathcs.clarku.edu/~djoyce/java/elements/bookI/propI12.html) | Partizione di un segmento sulla retta e perpendicolarità |

L’idea degli *Elementi* come dizionario di soglie attentive è un’ipotesi di modellazione. L’esperimento non ricostruisce le intenzioni di Euclide e non osserva partecipanti umani.

## Come si attiva un gruppo

La [lettura](attention.py) usa una somma con segno dei ruoli visibili. Ciascun ruolo è un vettore bipolare ottenuto legando il codice del ruolo al codice di presenza. Per confrontare la somma con un prototipo si sommano i prodotti scalari normalizzati fra ruoli, si divide per il numero di ruoli del prototipo e si limita il valore a [0, 1]. Nel controllo simbolico il prodotto vale 1 per lo stesso ruolo e 0 per ruoli distinti. Le due letture condividono prototipi, episodi, maschere, segni, pesi e regole.

Per ciascun gruppo, *b* è il punteggio del prototipo fisso ed *e* la media dei punteggi degli episodi associati, pari a zero quando la memoria è vuota. I pesi *w* sono i conteggi di coattivazione normalizzati per riga.

```text
dᵢ = bᵢ + (1 − bᵢ) × 0,50 × eᵢ
aᵢ(0) = dᵢ
aᵢ(t+1) = dᵢ + (1 − dᵢ) × 0,35 × Σⱼ wᵢⱼ aⱼ(t)
```

Dopo quattro aggiornamenti simultanei, ogni gruppo con punteggio almeno 0,70 apre una domanda. **Una domanda attiva non aggiunge una premessa al grafo.** Il punteggio non è una probabilità calibrata. La soglia numerica rimane fissa. Ciò che misuriamo è quanta informazione basta a superarla.

## Misure e controlli

- **K50** è il minimo numero di indizi per cui si attiva il gruppo in almeno metà delle combinazioni di quella dimensione e di ogni dimensione superiore. Si calcola per gruppo e per seed. Il rapporto mostra le medie. Il primo caso favorevole è registrato a parte come `min_k`. L’area media assegna lo stesso peso a ciascuno dei dieci livelli di visibilità.
- **Controlli di memoria** includono memoria congelata, etichette ruotate di due posizioni, ogni episodio associato a tutti i gruppi e propagazione disattivata. Il guadagno è positivo per costruzione. Anche associazioni fuori posto possono abbassare il K50.
- **Effetto immediato**, aggiunto dopo la prova pilota, confronta le variazioni di punteggio dei gruppi nominati nella tappa e degli altri gruppi. Qui ciascuna delle 512 combinazioni ha lo stesso peso. L’elenco dei gruppi di riferimento resta quello originale anche con etichette ruotate.
- **Prova inversa di I.6**, anch’essa esplorativa, ripresenta i due lati e la base intera con e senza il contrassegno degli angoli uguali. Ripete un antecedente già annotato. Sulla figura principale la base è descritta attraverso le sue parti.
- **Indizi contrari** cambiano un solo segno alla volta nei descrittori. Nello scaleno AC ≠ BC. Nel deltoide DA e DB non sono raggi opposti. Si confrontano solo le 256 coppie in cui il canale modificato è visibile. Quando è nascosto le letture coincidono per costruzione.

## Come interpretiamo il confronto

A 8192 dimensioni il K50 medio scende da 7,75 a 5,00. Nel simbolico scende da 7,80 a 5,00. L’accordo finale sulle singole decisioni è del **99,89%**. I ruoli casuali ad alta dimensione diventano quasi ortogonali, perciò in questo confronto la somiglianza fra ruoli distinti si avvicina allo zero del controllo simbolico. I dati non mostrano un vantaggio vettoriale nel richiamo. Il riferimento implementa una corrispondenza simbolica esatta con la stessa dinamica attentiva. Il risultato non si estende automaticamente a un dimostratore simbolico generale.

La variazione immediata favorisce i gruppi associati in tre tappe su quattro. Dopo I.5–6 il contrasto è −0,031. Quando si mostrano gli angoli alla base uguali, il punteggio vettoriale nella prova inversa sale da 0,500 a 0,615. Senza la marcatura sale comunque fino a 0,583. Una parte del cambiamento dipende dunque dagli indizi condivisi.

Il caso più informativo è lo scaleno. Con l’indizio cambiato visibile, il richiamo di LAL passa dal 68,8% sul caso compatibile al 6,2% sul controllo. La domanda sulla perpendicolarità rimane al 50% in entrambi. Conviene quindi misurare separatamente facilità di richiamo e sensibilità alle differenze fra figure.

Per un confronto successivo si possono tenere fissi questi dati e variare come vengono appresi i ruoli. Una prova discriminante richiederebbe di trasferire una relazione a figure nuove con corrispondenze parziali e gruppi concorrenti, a parità di informazioni e di numero di proposte consentite.

## Riproduzione

Dalla radice del repository con Python 3.10 o successivo. La generazione usa la libreria standard. Per i test occorre pytest.

```sh
python -m NMerovingio.experiments.attention_thresholds.benchmark --output NMerovingio/experiments/attention_thresholds/results
python -m NMerovingio.experiments.attention_thresholds.check_example
python -m pytest NMerovingio/tests NMerovingio/experiments -q
```

Il [benchmark](benchmark.py) esegue 16 codifiche per ciascuna delle dimensioni 512, 2048 e 8192, più un riferimento simbolico deterministico. Ripete il profilo con soglie 0,60 e 0,80. I seed variano la codifica della stessa figura. Le combinazioni si sovrappongono. Non sono repliche indipendenti di un esperimento cognitivo.

- [contract.json](results/contract.json) conserva figure, ruoli, annotazioni, descrittori e tutte le combinazioni.
- [results.json](results/results.json) conserva parametri, impronte dei sorgenti, profili per seed, controlli, misure aggregate e confronto appaiato.
- [trace.json](results/trace.json) conserva ricordi, contributi diretti, supporto episodico e quattro aggiornamenti per ciascuna vista d’esempio.
- [REPORT.md](results/REPORT.md) e [explore.html](results/explore.html) sono prodotti dallo stesso comando.
