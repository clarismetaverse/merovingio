# Un episodio visto da CD

Questa è la [prima traccia a 8.192 dimensioni con due costruzioni concorrenti](results/trace_bisector_complete_2.json). Le lettere A, B, C e D sono ripristinate per leggibilità. Nella traccia corrispondono rispettivamente a `w0_1`, `w0_8`, `w0_10` e `w0_9`.

## 1. Il primo incontro con CD

Il sistema dispone del grafo della costruzione, di AC = BC e di ∠ACD = ∠DCB. La coppia di angoli data orienta l'apertura in C. I due settori condividono il raggio da C verso D. CD entra nel gruppo come partizionatore. I segmenti incidenti chiudono due triangoli e il richiamo del blend SAS con lato comune porta CD anche dentro questa organizzazione.

Sono disponibili 17 aperture. Il gruppo in D è ancora assente dal registro.

## 2. Un ruolo appena acquisito orienta la scelta

Il sistema cerca quale raggio appartenga a un segmento che ha assunto il ruolo di partizionatore nel gruppo in C. La prima scelta nel confronto vettoriale è il raggio da D verso C, con somiglianza 0,3584. Il verso è cambiato e l'identità di CD è rimasta la stessa.

Solo ora il sistema riunisce ∠BDC e ∠CDA. I raggi esterni sono opposti. Il nuovo gruppo ha per intero un angolo piatto.

## 3. Dal gruppo alla domanda

Le due organizzazioni hanno in comune un raggio partizionatore e due settori. Il tipo dell'intero cambia. Il sistema conserva i ruoli comuni in uno schema astratto e i riferimenti ai due gruppi nell'episodio. CD riceve un secondo ruolo di partizionatore e quello di collegamento fra le due organizzazioni.

L'apertura dei due settori richiama l'uguaglianza che valeva in C. Ne nasce la domanda **«Anche ∠BDC e ∠CDA sono uguali?»**. Il sistema la registra come ipotesi e non modifica le premesse. Nella [traccia dello scaleno](results/trace_scalene_bisector_2.json) compare la stessa domanda, benché l'uguaglianza sia falsa.

## 4. Dopo la verifica

Il controllo locale usa AC = BC, CD comune e gli angoli compresi uguali. La congruenza dei due triangoli conferma AD = DB e l'uguaglianza degli angoli adiacenti in D. Questi ultimi formano insieme un angolo piatto. Soltanto a questo punto mediana e altezza diventano ruoli verificati di CD nel triangolo ABC.

| Momento | Prime 12 cifre dell'impronta del vettore | Nuove appartenenze di CD |
|---|---|---|
| Identità iniziale | `ac7046f15f50` | Segmento del workspace |
| Dopo l'apertura in C | `75b642431055` | Partizionatore in C e lato comune nel blend ipotizzato |
| Dopo l'apertura in D | `51a2fd17378b` | Partizionatore in D e collegamento fra i due gruppi |
| Dopo il controllo | `fa61949ef330` | Mediana e altezza di ABC |

Le impronte identificano rappresentazioni diverse. Per misurare cosa contengono, il richiamo inverso confronta il vettore finale con tutti gli indirizzi gruppo–ruolo del registro. In questo episodio recupera i sei indirizzi di CD ai primi sei posti. Il settimo è estraneo a CD.

## 5. Che cosa può servire domani

La [prova di trasferimento con dati mancanti](results/trace_transfer_partial.json) usa un episodio sorgente separato. Dall'esito consolidato si torna ai ruoli osservati prima della verifica. In una nuova figura l'assenza di un dato sui lati lascia aperta una possibilità. Un'esplicita disuguaglianza dei lati è invece un indizio contrario. La codifica vettoriale con segno conserva questa distinzione. La prova misura quale figura riceve attenzione per prima. Per affermare che il segmento è un'altezza occorre ancora verificarlo nel nuovo contesto.
