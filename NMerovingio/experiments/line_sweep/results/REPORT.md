# Panoptikon v0.9 · Quando emerge il parallelogramma?

[Esperimento interattivo da scaricare](explore.html) · [Protocollo](../README.md) · [Tracce](traces.json) · [Risultati completi](results.json) · [Figure](sweep.json)

## Una costruzione in due rotazioni

Due rette incidenti diventano parallele. Una prima trasversale rende confrontabili gli angoli ai due incroci. Se si aggiunge una seconda trasversale, i ruoli si possono scambiare. Il punteggio congiunto è il minore dei due punteggi. La soglia di richiamo è 0,70. La colonna finale è calcolata a parte con frazioni esatte.

Scarti orientati fra le direzioni, in gradi. Per questa tabella i vettori usano il seed 0.

| Prima coppia | Seconda coppia | Vettori 8192 | Simb. graduato | Simb. esatto | Due coppie parallele |
|---:|---:|---:|---:|---:|---|
| -13.50° | -11.31° | 0.007 | 0.000 | 0.000 | No |
| -3.43° | -11.31° | 0.049 | 0.058 | 0.000 | No |
| +0.00° | -11.31° | 0.048 | 0.058 | 0.000 | No |
| +0.00° | -6.84° | 0.433 | 0.433 | 0.000 | No |
| +0.00° | -4.00° | 0.665 | 0.667 | 0.000 | No |
| +0.00° | -3.43° | 0.723 | 0.717 | 0.000 | No |
| +0.00° | -0.57° | 0.961 | 0.958 | 0.000 | No |
| +0.00° | -0.00° | 1.000 | 1.000 | 1.000 | Sì |
| +0.00° | +0.57° | 0.950 | 0.950 | 0.000 | No |
| +0.00° | +4.00° | 0.659 | 0.658 | 0.000 | No |

## Intera griglia

Tra le 2401 configurazioni, 1 soddisfa entrambe le condizioni esatte. Per i vettori le celle riportano medie su 16 codifiche. Le attivazioni ulteriori indicano somiglianza con lo schema anche dove il controllo darebbe risposta negativa. L’accordo è con il simbolico graduato a soglia 0,70. Lo scarto è la differenza assoluta media di punteggio rispetto allo stesso riferimento.

| Metodo | Attive a 0,60 | A 0,70 | A 0,80 | Attive senza conferma a 0,70 | Accordo | Scarto |
|---|---:|---:|---:|---:|---:|---:|
| Simbolico esatto | 1.0 | 1.0 | 1.0 | 0.0 | 93.00% | 0.2476 |
| Simbolico graduato | 289.0 | 169.0 | 81.0 | 168.0 | 100.00% | 0.0000 |
| Vettori 512 | 286.1 | 157.5 | 71.8 | 156.5 | 98.70% | 0.0385 |
| Vettori 2048 | 280.9 | 156.5 | 71.2 | 155.5 | 99.38% | 0.0192 |
| Vettori 8192 | 287.4 | 165.2 | 77.6 | 164.2 | 99.84% | 0.0095 |
| Vettori 8192 senza ruoli | 430.6 | 242.6 | 116.3 | 241.6 | 96.90% | 0.1352 |

## Una sola scelta fra tre figure

Con una quinta retta compaiono tre gruppi di quattro rette e un unico parallelogramma. Ogni metodo riceve le stesse osservazioni. Si sceglie il punteggio maggiore anche se è sotto soglia. In parità il credito è ripartito in parti uguali. Una scelta casuale vale 33,33%. Ogni colonna usa 256 prove abbinate. Il rumore è la deviazione standard in gradi per incrocio.

| Metodo | 0° | 0,25° | 1° | 3° | Parità a 1° | Bersaglio sopra soglia a 1° |
|---|---:|---:|---:|---:|---:|---:|
| Simbolico esatto | 100.00% | 37.11% | 34.11% | 33.20% | 98.83% | 0.00% |
| Simbolico graduato | 100.00% | 93.75% | 75.98% | 58.59% | 1.17% | 100.00% |
| Vettori 512 | 99.98% | 92.81% | 75.65% | 57.71% | 0.07% | 99.90% |
| Vettori 2048 | 100.00% | 92.87% | 76.49% | 58.59% | 0.00% | 100.00% |
| Vettori 8192 | 100.00% | 93.68% | 76.32% | 58.91% | 0.00% | 100.00% |
| Vettori 8192 senza ruoli | 100.00% | 92.82% | 74.19% | 57.81% | 0.39% | 100.00% |

Si può manifestare un richiamo forte per più gruppi contemporaneamente. Superare la soglia e prevalere sui concorrenti sono due risultati distinti.

### Quanto pesa la somiglianza del concorrente?

A 1° di rumore, separiamo le prove in cui la quinta retta devia dalla prima di circa 0,57° o 1,72° da quelle con deviazione di circa 5,14° o 10,20°. La dispersione indica la deviazione standard fra codifiche sul totale delle prove a 1°, in punti percentuali. Le letture simboliche sono deterministiche a osservazioni fissate.

| Metodo | Vicina | Lontana | Dispersione |
|---|---:|---:|---:|
| Simbolico esatto | 33.85% | 34.38% | 0.00 |
| Simbolico graduato | 51.95% | 100.00% | 0.00 |
| Vettori 512 | 51.34% | 99.95% | 1.04 |
| Vettori 2048 | 52.98% | 100.00% | 0.98 |
| Vettori 8192 | 52.64% | 100.00% | 0.70 |
| Vettori 8192 senza ruoli | 48.39% | 100.00% | 0.26 |

## A quale trasversale appartiene l’angolo?

Prova separata di memoria su 120 pacchetti sintetici. Il candidato alternativo scambia i due angoli lasciandone invariato l’insieme. I pacchetti scambiati non sono necessariamente realizzabili come figura.

| Metodo | Preferenza per il binding originale | Scambio ancora sopra soglia |
|---|---:|---:|
| Simbolico esatto | 100.00% | 0.00% |
| Simbolico graduato | 100.00% | 40.00% |
| Vettori 512 | 100.00% | 38.39% |
| Vettori 2048 | 100.00% | 39.74% |
| Vettori 8192 | 100.00% | 40.00% |
| Vettori 8192 senza ruoli | 50.00% | 100.00% |

## Interpretazione

Il confronto graduato permette di anticipare il doppio parallelismo e tollera misure imprecise. La stessa gradualità può essere espressa sui simboli con una funzione della distanza angolare. Il test non stabilisce un vantaggio esclusivo dei vettori. Togliendo il legame con la trasversale si perde la capacità di distinguere lo scambio dei due valori nella prova di memoria.

La grammatica che compone due letture reciproche è stata programmata. Nessun metodo riceve il nome della figura o l’esito geometrico. La griglia descrive configurazioni della stessa famiglia, senza apprendimento lungo la traiettoria. La prova non misura la scoperta autonoma di una nuova regola.
