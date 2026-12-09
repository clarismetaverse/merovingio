# Esperimento di composizione vettoriale v0.4

Esecuzione locale: 32 seed per condizione; dimensioni [128, 512, 2048, 8192].
Nessun addestramento o chiamata Jev. Similarità e priorità sono punteggi, non probabilità.

## Risultati a 8192 dimensioni

| Caso | Condizione | D primo senza parità | Candidati primi, media | Recupero ruoli |
|---|---|---:|---:|---:|
| isosceles | bound_vectors | 100% | 1.00 | 100% |
| isosceles | unbound_bag | 0% | 2.00 | — |
| isosceles | no_genealogy | 0% | 3.00 | — |
| isosceles | symbolic_features | 100% | 1.00 | — |
| renamed_rotated_reflected | bound_vectors | 100% | 1.00 | 100% |
| renamed_rotated_reflected | unbound_bag | 0% | 2.00 | — |
| renamed_rotated_reflected | no_genealogy | 0% | 3.00 | — |
| renamed_rotated_reflected | symbolic_features | 100% | 1.00 | — |
| scalene | bound_vectors | 100% | 1.00 | 100% |
| scalene | unbound_bag | 0% | 2.00 | — |
| scalene | no_genealogy | 0% | 3.00 | — |
| scalene | symbolic_features | 100% | 1.00 | — |
| arbitrary_cevian | bound_vectors | 100% | 1.00 | 100% |
| arbitrary_cevian | unbound_bag | 0% | 2.00 | — |
| arbitrary_cevian | no_genealogy | 0% | 3.00 | — |
| arbitrary_cevian | symbolic_features | 100% | 1.00 | — |
| construction_removed | bound_vectors | bersaglio assente | 2.00 | 100% |
| construction_removed | unbound_bag | bersaglio assente | 1.00 | — |
| construction_removed | no_genealogy | bersaglio assente | 2.00 | — |
| construction_removed | symbolic_features | bersaglio assente | 2.00 | — |
| alternative_target_event | bound_vectors | 47% | 1.53 | 100% |
| alternative_target_event | unbound_bag | 0% | 1.00 | — |
| alternative_target_event | no_genealogy | 0% | 3.00 | — |
| alternative_target_event | symbolic_features | 0% | 3.00 | — |

## Interpretazione e limiti

La grammatica percettiva e i ruoli sono dichiarati a mano. Il sistema ricava dal grafo i settori angolari e le loro partizioni, poi confronta codifiche composizionali. Non apprende autonomamente che cosa sia una partizione.
Il Generic Space completo C–D non è in memoria: la mappa dei ruoli comuni viene costruita dopo il confronto. Il fuoco iniziale in C è fornito all’esperimento.
Il controllo scaleno e quello con ceviana arbitraria possono mantenere la stessa analogia strutturale. Nessuna uguaglianza o perpendicolarità viene certificata dal confronto.
Il baseline simbolico dispone degli stessi ruoli e della stessa genealogia. Il suo risultato va confrontato con quello vettoriale prima di attribuire ai vettori un vantaggio di selezione.
La rimozione della genealogia lascia analoghi strutturali equivalenti. Le parità sono registrate e non risolte usando ordine, nomi o risposta attesa.
Con genealogie indipendenti, il rumore fra codifiche può rompere arbitrariamente una parità (caso alternative_target_event). Una preferenza risultante non equivale a evidenza cognitiva; il prototipo non implementa ancora astensione o incertezza calibrata.
Il controllo di scambio dei ruoli è una corruzione sintetica della rappresentazione, non una seconda figura geometricamente realizzata.
I seed variano la codifica, non generano nuovi problemi geometrici. La composizione conserva i riferimenti esatti nel grafo e recupera i figli confrontandoli con i vettori noti: non è una decodifica senza memoria.
I risultati dimostrano al più il funzionamento della rappresentazione su queste scene; non dimostrano generalizzazione cognitiva, una teoria psicologica o il funzionamento di Jev.

## Provenienza del codice

- `core.py`: `788a8d8966796f84a71f9a68fced446c9154ffe00de5ac85b0a064fb88a77e1b`
- `benchmark.py`: `f73487a2cfb8221dbd3ee6e2be187164e63bf8a0d00de0ad68ab84e91a139b03`
