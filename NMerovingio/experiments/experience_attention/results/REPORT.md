# Panoptikon v0.10 · La stessa figura dopo sei esperienze

[Vista interattiva da scaricare](explore.html) · [Protocollo](../README.md) · [Dati di ingresso](contract.json) · [Traccia](trace.json) · [Risultati completi](results.json)

Le rette p e q vengono riportate all’incrocio di partenza dopo ogni episodio. Il loro angolo acuto è di circa 47,73°, osservato come 47,7°. Il primo stato contiene già l’esperienza del solo incrocio. Non viene fornito un obiettivo. La soglia di apertura è 0,40. Le medie vettoriali sono su 16 codifiche per dimensione.

## Quanto spazio conserva la domanda locale?

La quota è il punteggio di una domanda diviso per la somma di tutti i punteggi. Un calo di quota può dipendere interamente dalla comparsa di altre domande. La prima colonna numerica permette di controllare il punteggio locale prima della normalizzazione.

| Dopo | Locale grezzo, vettori | Quota locale, vettori | Graduato | Esatto | Domande aperte, vettori |
|---|---:|---:|---:|---:|---:|
| Incrocio | 0.995 | 100.00% | 100.00% | 100.00% | 1.00 |
| Triangolo | 0.991 | 49.91% | 50.00% | 50.00% | 2.00 |
| Parallele | 0.989 | 39.86% | 40.00% | 40.00% | 3.00 |
| Due tagli | 0.992 | 33.35% | 33.33% | 33.33% | 4.00 |
| Parallelogramma | 0.988 | 28.46% | 28.57% | 28.57% | 5.00 |
| Diagonale | 0.988 | 22.22% | 22.26% | 25.00% | 6.00 |

## Risposta finale, a parità di angolo

Le colonne riportano punteggi grezzi. Con x e y si assegnano due identità mai incontrate alla stessa geometria. Cambiare coerentemente i nomi in tutta la storia conserverebbe invece la continuità.

| Metodo | Scambio su p,q | Scambio su x,y | Diagonale su p,q | Diagonale su x,y |
|---|---:|---:|---:|---:|
| Vettori 8192 | 0.496 | 0.003 | 0.982 | 0.491 |
| Simbolico graduato | 0.500 | 0.000 | 0.992 | 0.492 |
| Simbolico esatto | 0.500 | 0.000 | 0.500 | 0.000 |

## Controlli sulla causa del richiamo

Vettori a 8192 dimensioni, stato finale. Le associazioni ruotate conservano per costruzione la somma dei punteggi e il numero di aperture. La domanda locale resta fissa. Il controllo sui proprietari è esplorativo ed è stato aggiunto dopo la prima lettura.

| Condizione | Aperte su p,q | Quota locale | Scambio su p,q | Diagonale su p,q | Diagonale su x,y |
|---|---:|---:|---:|---:|---:|
| Memoria completa | 6.00 | 22.22% | 0.496 | 0.982 | 0.491 |
| Memoria congelata | 1.00 | 100.00% | 0.000 | 0.000 | 0.000 |
| Elementi fermi | 3.00 | 49.85% | 0.003 | 0.491 | 0.491 |
| Sole appartenenze | 6.00 | 16.57% | 0.493 | 0.491 | 0.000 |
| Associazioni ruotate | 6.00 | 22.22% | 0.495 | 0.496 | 0.003 |
| Solo angoli delle rette osservate | 6.00 | 24.95% | 0.496 | 0.494 | 0.000 |
| Diagonale BD | 6.00 | 24.95% | 0.496 | 0.495 | 0.004 |

L’angolo tra AC e i lati u e v misura circa 47,55°. Quello tra AC e i lati p e q misura circa 27,30°. Il confronto di gruppo permette a p e q di richiamare l’angolo di altri membri. Se il confronto angolare si limita alle rispettive appartenenze o se la storia usa BD, il supporto in più quasi scompare. La selezione per somiglianza angolare non certifica alcuna diagonale nel disegno attuale.

## Lettura dei ruoli dagli elementi

Per ogni elemento si interrogano tutte le coppie gruppo–ruolo note. La soglia di decodifica è 0,10. Il riferimento è il registro delle appartenenze inserite. Qui si misura la fedeltà della memoria.

| Metodo | Ruoli ricordati | Falsi richiami tra ruoli estranei |
|---|---:|---:|
| Vettori 512 | 99.70% | 0.78% |
| Vettori 2048 | 100.00% | 0.00% |
| Vettori 8192 | 100.00% | 0.00% |
| Simbolico graduato | 100.00% | 0.00% |
| Simbolico esatto | 100.00% | 0.00% |

## Sensibilità delle aperture

Media del numero di aperture finali sulle rette note con 8192 dimensioni. Il peso residuo va alla somiglianza angolare. Le differenze vicino al confine di decisione dipendono anche dalle fluttuazioni della codifica.

| Peso delle appartenenze | Soglia 0,30 | 0,40 | 0,50 |
|---|---:|---:|---:|
| 0.25 | 3.00 | 3.00 | 3.00 |
| 0.50 | 6.00 | 6.00 | 4.56 |
| 0.75 | 6.00 | 6.00 | 6.00 |

## Controllo su altre inclinazioni

Richiamo grezzo della diagonale su due identità nuove. Ogni riga è una lettura indipendente della stessa memoria finale. Le inclinazioni speculari condividono l’angolo acuto per definizione.

| Pendenza di q | Angolo acuto | AC vettori | AC graduato | AC esatto | BD vettori |
|---:|---:|---:|---:|---:|---:|
| -1.50 | 56.3° | 0.132 | 0.133 | 0.000 | 0.004 |
| -1.35 | 53.5° | 0.250 | 0.250 | 0.000 | 0.004 |
| -1.25 | 51.3° | 0.341 | 0.342 | 0.000 | 0.004 |
| -1.10 | 47.7° | 0.491 | 0.492 | 0.000 | 0.004 |
| -1.00 | 45.0° | 0.395 | 0.396 | 0.000 | 0.111 |
| -0.90 | 42.0° | 0.271 | 0.271 | 0.000 | 0.235 |
| -0.80 | 38.7° | 0.134 | 0.133 | 0.000 | 0.372 |
| -0.70 | 35.0° | 0.179 | 0.179 | 0.000 | 0.475 |
| -0.60 | 31.0° | 0.347 | 0.346 | 0.000 | 0.307 |
| -0.50 | 26.6° | 0.471 | 0.471 | 0.000 | 0.125 |
| -0.40 | 21.8° | 0.271 | 0.271 | 0.000 | 0.003 |
| +1.00 | 45.0° | 0.395 | 0.396 | 0.000 | 0.111 |
| +1.10 | 47.7° | 0.491 | 0.492 | 0.000 | 0.004 |
| +1.25 | 51.3° | 0.341 | 0.342 | 0.000 | 0.004 |
| +1.35 | 53.5° | 0.250 | 0.250 | 0.000 | 0.004 |
| +1.50 | 56.3° | 0.132 | 0.133 | 0.000 | 0.004 |

## La preferenza si inverte?

Controllo esplorativo scelto dopo avere osservato le altre inclinazioni. Si confrontano due storie della stessa lunghezza su identità nuove. Cambia soltanto la diagonale dell’ultimo episodio. Ogni cella indica il punteggio della domanda sulla diagonale dopo AC meno quello dopo BD. Un valore negativo favorisce la storia con BD. La colonna finale è la differenza tra le prime due.

| Metodo | A 47,7° | A 35,0° | Differenza |
|---|---:|---:|---:|
| Vettori 8192 | +0.487 | -0.296 | +0.783 |
| Simbolico graduato | +0.492 | -0.296 | +0.787 |
| Simbolico esatto | +0.000 | +0.000 | +0.000 |

La diagonale più evocata cambia con l’angolo nella lettura vettoriale e in quella simbolica graduata. Il confronto esatto non trova coincidenze al decimo di grado in queste due prove. La regola angolare è assegnata e ogni memoria ha visto una sola diagonale. Non è una scelta fra due diagonali in una memoria che le conosce entrambe.

## Che cosa possiamo concludere

L’arricchimento dei ruoli cambia le domande accessibili. Lo stesso effetto si ottiene con un indice simbolico graduato. Il richiamo della diagonale su identità nuove deriva soprattutto dalla vicinanza fra angoli. La coppia di rette da sola non determina come proseguire la costruzione.

Gli episodi, le domande associate, i pesi e la regola di apertura sono predisposti. Non vi è una risposta ottima indipendente. La ridistribuzione dell’attenzione non dimostra un miglioramento della capacità di risolvere problemi o la scoperta spontanea delle domande.
