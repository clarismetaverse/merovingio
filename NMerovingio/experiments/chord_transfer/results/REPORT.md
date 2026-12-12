# Panoptikon v0.11 · La costruzione di III.3

[Protocollo](../README.md) · [Esplora la figura](explore.html) · [Risultati completi](results.json)

Il sistema seleziona una coppia di segmenti mancanti fra tutte quelle possibili. Si valuta se OA e OB sono la sola coppia al primo posto. Le due direzioni di III.3 sono eseguite separatamente. Le percentuali vettoriali misurano la stabilità su 16 codifiche della stessa struttura. Il simbolico e il conteggio sono deterministici. Uno zero può indicare una parità.

## Premessa · AM = MB

| Caso | Coppie | Vettori 512 | 2048 | 8192 | Graduato | Esatto | Conteggio |
|---|---:|---:|---:|---:|---:|---:|---:|
| Soli incroci | 15 | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% |
| O punto medio di CD | 15 | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% |
| Raggi uguali | 15 | 62.50% | 68.75% | 100.00% | 100.00% | 100.00% | 100.00% |
| Tre punti extra | 351 | 62.50% | 68.75% | 100.00% | 100.00% | 100.00% | 100.00% |
| Due corde, una marcata | 190 | 43.75% | 43.75% | 87.50% | 100.00% | 100.00% | 100.00% |
| Due corde marcate | 190 | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% |
| Senza diametro | 36 | 68.75% | 81.25% | 100.00% | 100.00% | 0.00% | 100.00% |
| Centro dichiarato errato | 28 | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% |

### Prime proposte nella figura con raggi uguali

| Metodo | Prime coppie, seed 0 | Posizione media di OA e OB | Credito con parità |
|---|---|---:|---:|
| Vettori 8192 | OA + OB | 1.00 | 100.00% |
| Simbolico graduato | OA + OB | 1.00 | 100.00% |
| Simbolico esatto | OA + OB | 1.00 | 100.00% |
| Conteggio senza esperienza | OA + OB | 1.00 | 100.00% |
| Prima regola vettoriale | AC + OA / BC + OB | 15.00 | 0.00% |
| Soli scaleni, graduato | AC + BC / OA + OB / AD + BD | 1.00 | 33.33% |
| Nessun criterio | Tutte | 1.00 | 6.67% |

La posizione conta le coppie strettamente migliori più uno. Il credito vale 1/k se OA e OB sono fra i k primi ex aequo. La prova senza diametro omette anche la premessa e compare identica in entrambe le tabelle.

## Premessa · CD perpendicolare ad AB

| Caso | Coppie | Vettori 512 | 2048 | 8192 | Graduato | Esatto | Conteggio |
|---|---:|---:|---:|---:|---:|---:|---:|
| Soli incroci | 15 | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% |
| O punto medio di CD | 15 | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% |
| Raggi uguali | 15 | 43.75% | 75.00% | 100.00% | 100.00% | 100.00% | 100.00% |
| Tre punti extra | 351 | 43.75% | 75.00% | 100.00% | 100.00% | 100.00% | 100.00% |
| Due corde, una marcata | 190 | 31.25% | 43.75% | 81.25% | 100.00% | 100.00% | 100.00% |
| Due corde marcate | 190 | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% |
| Senza diametro | 36 | 68.75% | 81.25% | 100.00% | 100.00% | 0.00% | 100.00% |
| Centro dichiarato errato | 28 | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% |

### Prime proposte nella figura con raggi uguali

| Metodo | Prime coppie, seed 0 | Posizione media di OA e OB | Credito con parità |
|---|---|---:|---:|
| Vettori 8192 | OA + OB | 1.00 | 100.00% |
| Simbolico graduato | OA + OB | 1.00 | 100.00% |
| Simbolico esatto | OA + OB | 1.00 | 100.00% |
| Conteggio senza esperienza | OA + OB | 1.00 | 100.00% |
| Prima regola vettoriale | AC + OA / BC + OB | 15.00 | 0.00% |
| Soli scaleni, graduato | AC + BC / OA + OB / AD + BD | 1.00 | 33.33% |
| Nessun criterio | Tutte | 1.00 | 6.67% |

La posizione conta le coppie strettamente migliori più uno. Il credito vale 1/k se OA e OB sono fra i k primi ex aequo. La prova senza diametro omette anche la premessa e compare identica in entrambe le tabelle.

## Come leggere il risultato

La prima regola premiava anche la coincidenza di informazioni assenti e fallisce nel caso standard. Dopo la prova pilota abbiamo cambiato la rappresentazione e la regola per valorizzare solo relazioni presenti. È un risultato esplorativo sulla stessa famiglia di figure.

Con le sole incidenze tre vertici possono completare il triangolo sulla corda. Marcare O come punto medio di CD non basta ai descrittori attuali. L’uguaglianza di tutte le distanze dal centro ai punti della circonferenza distingue O. Il conteggio degli indizi senza memoria ottiene anch’esso la scelta desiderata.

Con due corde marcate ci sono due completamenti equivalenti. Lo zero nella colonna delle scelte uniche non implica che la proposta sia sbagliata. Se la classe di distanze uguali è associata artificialmente a X, il sistema può seguire X. Se il centro non è disponibile, OA e OB non sono candidabili e non si assegna un punteggio. Il programma non ha una regola di astensione.

Le 24 trasformazioni di ogni caso conservano lo stesso insieme di descrittori e lo stesso bersaglio a meno dei nomi. Non sono repliche indipendenti. Il bersaglio misurato è la costruzione di Euclide, senza escludere procedimenti alternativi.
