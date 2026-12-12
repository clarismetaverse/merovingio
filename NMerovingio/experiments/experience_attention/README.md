# Panoptikon v0.10 · Ritornare alle stesse rette

Due osservatori guardano lo stesso incrocio. Uno ha esperienza soltanto dei suoi angoli. L’altro ha incontrato triangoli, parallele, trasversali, un parallelogramma e la sua diagonale. Quali domande si rendono disponibili a ciascuno?

[Vista interattiva da scaricare](results/explore.html) · [Rapporto completo](results/REPORT.md) · [Traccia degli aggiornamenti](results/trace.json)

## Come leggere la prova

Apri il file HTML in un browser. La figura di prova è sempre la stessa. Dopo ogni esperienza riportiamo p e q nella posizione iniziale della [v0.9](../line_sweep/README.md), con p orizzontale, q di pendenza −1,10 e un angolo acuto di circa 47,73°. I tre metodi ricevono un incrocio descritto da due identità e dall’angolo acuto arrotondato a 47,7°. Il disegno è un riferimento per il lettore. Non vengono processati pixel.

1. Passa da **Incrocio** a **Diagonale**. Le barre mostrano il supporto di ciascuna domanda. Scegli **Quota di attenzione** per vedere il peso relativo.
2. Confronta **Memoria completa**, **Elementi fermi** e **Memoria congelata**. I primi due modelli hanno visto gli stessi episodi. Solo il primo aggiorna le rappresentazioni degli elementi oltre l’incrocio.
3. Torna a **Memoria completa** e passa a **Identità nuove**. La geometria resta la stessa e i nuovi identificatori non hanno una storia. Questo è diverso da una rinomina coerente nell’intero registro.
4. Alla tappa finale confronta la domanda sulla diagonale con **Solo angoli delle rette osservate** e **Diagonale BD**. Seleziona **Somiglianza angolare** per isolare il contributo degli angoli.

La vista mostra la codifica 0 a 8192 dimensioni. Il rapporto usa le medie di 16 codifiche. Le domande rappresentano possibili continuazioni della costruzione. Una retta che è stata parallela a un’altra durante un’esperienza può tornare a intersecarla. Nessun ricordo costituisce una premessa geometrica nel disegno corrente.

## Quali esperienze si accumulano

[episodes.py](episodes.py) ricava i contatti dalla geometria della [v0.9](../line_sweep/geometry.py). Il primo stato è il confronto di riferimento. Ogni tappa aggiunge un gruppo annotato, con i ruoli e gli incroci pertinenti. Si conservano gli identificatori p e q lungo le rotazioni.

| Episodio | Nuova esperienza | Ruoli di p e q |
|---|---|---|
| Incrocio | Si confrontano i settori opposti in O | Bracci dell’incrocio |
| Triangolo | Una terza retta u chiude due raggi | Lati del triangolo |
| Parallele | q ruota fino a essere parallela a p, u le taglia | Supporti |
| Due tagli | Si aggiunge una seconda trasversale v | Supporti della fascia |
| Parallelogramma | v ruota fino a essere parallela a u | Supporti e trasversali nelle due letture reciproche |
| Diagonale | AC divide il parallelogramma in due triangoli | Lati dei triangoli, con AC comune |

I ruoli sono annotati nel programma, insieme alle sei domande che possono essere richiamate. Non si assegna una domanda da preferire durante la prova. L’episodio finale alternativo usa BD, lasciando invariati i primi cinque. A ogni tappa si esegue una lettura senza scrittura. La [traccia](results/trace.json) conserva l’impronta dell’ingresso fisso, gli aggiornamenti per elemento, la decodifica dei ruoli e i due tipi di lettura.

## Rivettorializzazione e controllo simbolico

[memory.py](memory.py) riutilizza la [memoria della v0.7](../generative_memory/memory.py). Per ogni elemento incontrato si conserva un’identità stabile. Quando entra in un nuovo gruppo, il vettore attivo si ricostruisce da tutte le sue appartenenze accumulate. Per ogni appartenenza ci sono due contributi. Il primo lega con XOR gruppo e ruolo. Il secondo lega anche lo stato osservato e l’origine dell’esperienza. La maggioranza bit per bit dell’identità e dei contributi costituisce il vettore dell’elemento. Il numero di dimensioni resta costante. I gruppi passati rimangono nel registro.

Per leggere un elemento si confronta il suo vettore con ogni indirizzo gruppo–ruolo disponibile tramite somiglianza bipolare. Si usa il massimo fra i ruoli del gruppo. Sotto 0,10 la lettura vale zero. Sopra questa soglia si divide la somiglianza per il contributo atteso di una componente casuale della maggioranza, limitando il risultato a 1. Con n appartenenze il fattore usato è C(2n,n) / 4ⁿ. Si usa dal registro il numero di appartenenze per compensare il carico. Il ruolo corrispondente si ricava dal vettore. Il simbolico interroga un indice esatto delle stesse coppie gruppo–ruolo.

Per ciascuna domanda calcoliamo due contributi.

- **Appartenenza M.** Media della risposta delle due rette al gruppo. Per identità nuove vale zero.
- **Somiglianza A.** Massimo confronto dell’angolo acuto osservato con gli angoli registrati nel gruppo. Il simbolico esatto richiede uguaglianza al decimo di grado. Il graduato usa max(0, 1 − δ/12°). I vettori usano i [codici angolari della v0.9](../line_sweep/model.py) e troncano a zero le somiglianze negative.

Il punteggio grezzo è αM + (1 − α)A. Il peso principale α è 0,50. La quota relativa divide il punteggio per la somma sulle sei domande. Se manca qualunque supporto le quote sono poste a zero e viene segnalata l’assenza di supporto. La soglia di apertura di 0,40 è una scelta per questa scala, diversa dalla v0.9. Il rapporto esplora anche 0,30 e 0,50 e pesi di 0,25 e 0,75. La quota è una misura convenzionale della ripartizione dell’attenzione, senza calibrazione probabilistica.

**I due canali sono separati.** La rivettorializzazione riguarda il recupero dei ruoli. L’angolo è confrontato con una memoria episodica accessibile anche al simbolico. Non si può attribuire al vettore aggiornato un effetto che rimane anche con elementi fermi.

## Controlli e risultati

| Condizione | Che cosa misura |
|---|---|
| Memoria congelata | Ripete il primo stato, senza nuovi episodi |
| Elementi fermi | Registra gli episodi angolari, mantiene fermi i ruoli del primo stato |
| Sole appartenenze | Esclude il contributo angolare |
| Associazioni ruotate | Ruota di una posizione il collegamento fra punteggi e domande successive all’incrocio, a parità di massa |
| Solo angoli delle rette osservate | Per ogni retta considera solo gli angoli a cui ha partecipato, poi fa la media. Con identità nuove il supporto è assente per definizione |
| Diagonale BD | Cambia il contenuto angolare dell’ultimo episodio senza cambiare la quantità di esperienza |

Con i vettori a 8192 dimensioni, le stesse rette aprono una domanda con memoria congelata, tre con gli elementi fermi e sei con la memoria completa. Anche le sole appartenenze bastano per aprirne sei. Questo segue dalla presenza di p e q in tutti i gruppi, dal peso 0,50 e dalla soglia 0,40. Le associazioni ruotate mantengono lo stesso numero di aperture per costruzione. Non abbiamo una misura indipendente della loro utilità.

Il punteggio grezzo della domanda locale passa da 0,995 a 0,988 e la quota dal 100% al 22,22%. Le nuove associazioni si aggiungono a una lettura locale sostanzialmente stabile. Il simbolico graduato arriva al 22,26% e quello esatto al 25%.

L’episodio della diagonale distingue due tipi di richiamo. Il punteggio su p e q è 0,982. Se si usano solo gli angoli appartenuti a p e q scende a 0,494. La corrispondenza più forte coinvolge AC e gli altri due lati, u e v, con un angolo di circa 47,55°. Con due identità nuove la somiglianza basta a mantenere un punteggio di 0,491. Usando BD al posto di AC scende a 0,004. Il simbolico graduato riproduce lo stesso andamento. Il controllo sui proprietari e il confronto a 35° sono esplorativi, aggiunti dopo le prime osservazioni.

Il modello combina memorie per appartenenza e per somiglianza. Restano da verificare la generazione autonoma delle domande, l’utilità per un compito indipendente e il trasferimento di una struttura oltre la semplice vicinanza degli angoli. I risultati riguardano simulazioni su una famiglia di costruzioni. I seed variano la codifica, senza fornire nuove osservazioni geometriche indipendenti.

## Riproduzione

Dalla radice del repository con Python 3.10 o successivo. Il benchmark usa la libreria standard. Occorre pytest per i test.

```sh
python -m NMerovingio.experiments.experience_attention.benchmark --output NMerovingio/experiments/experience_attention/results
python -m pytest NMerovingio/tests NMerovingio/experiments -q
```

[benchmark.py](benchmark.py) esegue le sette condizioni su 512, 2048 e 8192 dimensioni con 16 seed per dimensione e due riferimenti simbolici. Per ciascuna condizione vengono inoltre ripresentate 16 inclinazioni finali, incluse alcune speculari. I [dati di ingresso](results/contract.json) e i [risultati per codifica](results/results.json) sono conservati insieme alle impronte dei sorgenti.
