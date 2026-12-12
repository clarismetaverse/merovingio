# NMerovingio

A deliberately tiny research reasoner for Euclid Book I, restricted to the **isosceles workspace** and propositions **I.5, I.6, I.7, I.18, I.19**.

This introduction describes the existing executable prototype and its original experiment. The [Panoptikon v0.3 research specification](docs/Merovingio_Panoptikon_Fondamenti_v0_3.md) develops the cognitive process separately, including perception of the current graph, construction history and probabilistic grouping. Its I.10 fixture is illustrative and is not yet consumed by the engine.

The goal is not theorem proving by broad search. The goal is to test whether a reasoner can **generate useful analogies and disanalogies from a single stabilized Gestalt**, especially the counterfactual pattern made explicit by I.6.

## Core hypothesis

Use the isosceles triangle as a base Gestalt:

- equal sides <-> equal base angles
- a counterfactual is created by minimally breaking one correspondence
- preserved correspondences become epistemic contacts
- the break is run through the workspace until it propagates, closes coherently, or produces an incompatible Gestalt
- a stabilized counterfactual may become a new base case for later reasoning

The first target is not to reproduce Euclid's proofs verbatim. It is to reconstruct a **visual-inferential grammar** capable of rediscovering relations among I.5, I.6, I.7, I.18 and I.19.

## Allowed primitives

Construction / visual operators:

- `OVERLAY`
- `BREAK_SIDE_EQUALITY`
- `BREAK_ANGLE_EQUALITY`
- `PRESERVE_CONTACT`
- `EXTEND_COLLINEAR`
- `PART_WHOLE`
- `JOIN`
- `RUN`
- `ELIMINATE_INCOMPATIBLE`
- `STABILIZE`

The engine should prefer **minimal breaks**: preserve as much of the base mapping as possible and perturb exactly one relation first.

## Proposition roles

- **I.5**: forward equality pattern: equal sides -> equal base angles.
- **I.6**: counterfactual / converse pressure: equal base angles resist a side-inequality break.
- **I.7**: uniqueness / no-second-closure constraint for a fixed side configuration.
- **I.18**: propagate an ordered side disanalogy into an ordered opposite-angle disanalogy.
- **I.19**: propagate the ordered angle disanalogy back toward the opposite side; can be read as residual elimination once equality and reverse-order cases are blocked.

## Minimal experiment

1. Instantiate the isosceles base Gestalt.
2. Generate only two one-break counterfactuals:
   - one side becomes greater / smaller;
   - one base angle becomes greater / smaller.
3. Retrieve only proposition-patterns whose inferential role matches the active tension.
4. Run candidate continuations.
5. Record:
   - preserved contacts,
   - broken correspondences,
   - eliminated states,
   - newly inferred relations,
   - whether a new Gestalt stabilizes.
6. Do **not** inject a visual analogy to the target theorem.

## Research success criterion

A run is interesting when NMerovingio reaches a useful proposition path because the **inferential tension** of the counterfactual recalls a previous Gestalt, not because the target theorem or its diagram was supplied.

In particular, we want to observe paths such as:

`isosceles base -> minimal break -> counterfactual run -> contact with known equality/disquality regime -> elimination / propagation -> I.18 or I.19-like relation`

## Files

### Panoptikon v0.12 — come cambia il focus dopo il triangolo inscritto

[Protocollo](experiments/open_directions/README.md) · [Risultati](experiments/open_directions/results/REPORT.md) · [Esperimento HTML da aprire in locale](experiments/open_directions/results/explore.html)

### Panoptikon v0.11 — dai triangoli alla corda di III.3

- [Protocollo](experiments/chord_transfer/README.md) per proporre due segmenti nella figura di III.3 con una memoria di soli triangoli.
- [Risultati](experiments/chord_transfer/results/REPORT.md) e [vista interattiva da scaricare](experiments/chord_transfer/results/explore.html) confrontano vettori, simbolico e conteggio senza esperienza.

### Panoptikon v0.10 — ritornare alle stesse rette dopo ogni esperienza

- [Protocollo](experiments/experience_attention/README.md) per aggiornare i vettori degli elementi e confrontare il richiamo con due letture simboliche a geometria invariata.
- [Risultati](experiments/experience_attention/results/REPORT.md) e [vista interattiva da scaricare](experiments/experience_attention/results/explore.html) distinguono il contributo delle appartenenze dalla somiglianza fra angoli.

### Panoptikon v0.9 — dalle rette incidenti al parallelogramma

- [Protocollo](experiments/line_sweep/README.md) per formare due letture della stessa figura scambiando i ruoli di supporti e trasversali.
- [Risultati](experiments/line_sweep/results/REPORT.md) e [vista interattiva da scaricare](experiments/line_sweep/results/explore.html) confrontano vettori, simbolico esatto e simbolico graduato su 2.401 configurazioni e tre figure concorrenti.

### Panoptikon v0.8 — soglie attentive e richiamo senza obiettivo

- [Protocollo](experiments/attention_thresholds/README.md) per misurare quanti indizi bastano ad attivare cinque gruppi dopo sette episodi del libro I.
- [Risultati](experiments/attention_thresholds/results/REPORT.md) e [vista interattiva da scaricare](experiments/attention_thresholds/results/explore.html) confrontano vettori e corrispondenza simbolica sulle stesse 512 combinazioni.

### Panoptikon v0.7 — formazione e memoria dei Generic Spaces

- [Esperimento e protocollo](experiments/generative_memory/README.md) per formare un nuovo gruppo durante l'esplorazione, aggiornare i vettori degli elementi e consolidare i ruoli verificati.
- [Il percorso di CD](experiments/generative_memory/ESEMPIO.md) segue la formazione delle due partizioni, la domanda sugli angoli in D e il successivo controllo SAS.
- [Risultati](experiments/generative_memory/results/REPORT.md) e [replica](experiments/generative_memory/results_replication/REPORT.md) confrontano aggiornamento, memoria congelata, percorso diretto e indice simbolico.

### Panoptikon v0.6 — tre obiettivi nello stesso workspace

- [Confronto vettoriale dell'attenzione](experiments/vector_goals/README.md) — divisione della base, perpendicolarità e divisione dell'angolo al vertice, con costruzione e memoria dei Generic Spaces mantenute fisse.
- [Risultati e controlli](experiments/vector_goals/results/REPORT.md) — modello completo, assenza dell'obiettivo, solo obiettivo e assenza della storia; distinzione fra nuove domande e riattivazione di relazioni già date.

L'obiettivo può cambiare il sottogruppo aperto nello stesso blend SAS. Semantica dei compiti e grammatica percettiva restano esplicite; non si tratta di nuove dimostrazioni certificate. Le versioni precedenti sono conservate.

### Panoptikon v0.5 — memoria vettoriale dei blend

- [Generic Spaces SAS e SAS con lato comune](experiments/vector_blends/README.md) — composizione di spazi angolari, segmenti e opposizioni lato–angolo; richiamo da indizi parziali e apertura dei componenti tramite vettori.
- [Risultati e limiti](experiments/vector_blends/results/REPORT.md) — identità del segmento condiviso, angolo compreso o non compreso, trasferimento alla mediana e perturbazione della codifica.

Questa versione privilegia la rappresentazione vettoriale. La memoria iniziale di Generic Spaces è esplicita, il ranking è vettoriale e le domande generate restano ipotesi. La v0.4 e le specifiche precedenti sono conservate.

### Panoptikon v0.4 — esperimento vettoriale

- [Prototipo e protocollo](experiments/vector_composition/README.md) — binding ruolo–riempimento, composizione e recupero dei raggruppamenti generati dalla costruzione; prosecuzione dalle partizioni angolari in C e D.
- [Risultati riproducibili](experiments/vector_composition/results/REPORT.md) — confronto con rimozione dei ruoli, rimozione della genealogia e riferimento simbolico; include scaleno e ceviana arbitraria.

È un esperimento separato dal reasoner e da Jev. La selezione strutturale può suggerire nuove domande, senza certificare uguaglianze; il confronto simbolico riesce anch'esso, quindi non è ancora dimostrato un vantaggio cognitivo dei vettori. Le specifiche v0.2 e v0.3 restano conservate.

### Panoptikon v0.3 — processo cognitivo

- [Fondamenti v0.3](docs/Merovingio_Panoptikon_Fondamenti_v0_3.md) — spazi di premessa e conclusione, role binding ipotetico, apertura delle Gestalt e propagazione di plausibilità; §7.4 include `target_instantiation_line` e l'obiettivo dell'istanziazione.
- [Fixture cognitiva I.10 v0.3](tests/fixtures/Merovingio_I10_CognitiveProcess_Fixture_v0_3.yaml) — input W1 con alternative di binding, traccia illustrativa dei Generic Spaces e riferimento di certificazione distinto.

La costruzione, il grafo e la loro genealogia alimentano la scelta cognitiva. SAS può emergere come framing conclusivo; il controllo formale certifica la relazione proposta. Pesi delle bolle, regole di apertura/disassemblaggio e integrazione Jev restano da progettare. La fixture non va inviata integralmente al modello: `cognitive_input` è l'input iniziale, mentre le sezioni `*_do_not_submit` sono riferimenti d'autore per la valutazione.

La v0.3 rivede il nucleo cognitivo della v0.2 conservandone i file originali, senza modificare il reasoner o attestare esperimenti Jev.

Il §5.4bis segue anche la prosecuzione dalle partizioni in C e D: i Generic Spaces generati portano all'attenzione nuove domande e proposizioni, e possono orientare l'esplorazione oltre il goal iniziale.

### Panoptikon v0.2 — bridge planning

- [Fondamenti del modello teorico v0.2](docs/Merovingio_Panoptikon_Fondamenti_v0_2.md) — ontologia, BridgePotential e ranking congiunto Frame + Bridge + RoleMap; capitoli 5 e 7 per I.10.
- [Fixture I.10 pre-costruzione v0.2](tests/fixtures/Merovingio_I10_BridgePlanning_Fixture_v0_2.yaml) — stato W1, piano bisettrice + I.4/LAL, negativo circolare I.8/LLL e piano incompleto.

I due file conservano i contenuti della Library. La fixture è una specifica del testbed, non un test già eseguito dal motore: D e CD sono output proposti, e AD=DB va certificato solo dopo costruzione e verifica. Jev ordina i candidati; costruzione e certificazione restano deterministiche.

La v0.2 affianca [Panoptikon v0.1](PANOPTIKON_V01.md) e il suo [schema](graph/panoptikon_v0_1.json), senza sostituirli né cambiare la versione dell'architettura cognitiva.

Nomi equivalenti fra documento e fixture: I.4/LAL (`EUCLID_I_4_LAL`) = `EUCLID_I4_SAS`; I.8/LLL = `EUCLID_I8_SSS`; I.9 = `EUCLID_I9_ANGLE_BISECTOR`. Le uguaglianze AC=BC e AB=BC della fixture implicano AC=AB, riportata nello stato W1 del documento.

- `SPEC.md` — conceptual and computational contract.
- `data/propositions.json` — tiny proposition memory.
- `src/reasoner.py` — minimal executable prototype.
- `tests/test_reasoner.py` — sanity checks for counterfactual generation and proposition retrieval.
