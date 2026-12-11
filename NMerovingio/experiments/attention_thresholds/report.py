"""Human-readable paired report and offline interactive view."""
from __future__ import annotations

import json
from pathlib import Path
from statistics import mean

from .attention import Matcher, Attention, THRESHOLD
from .protocol import STAGES, LESSONS, FEATURES, PRIOR

LABELS = {'SAS': 'LAL / SAS', 'opposition': 'Opposizione lato–angolo',
          'apex_partition': 'Partizione in C', 'base_partition': 'Partizione di AB',
          'perpendicular': 'Perpendicolarità'}


def render(result, example):
    dim = max(result['dimensions'])
    def by(**wanted):
        return [r for r in result['summary'] if all(r[k] == v for k, v in wanted.items())]
    def pick(stage, space, mode='learned', engine='vector', cutoff=THRESHOLD):
        return by(engine=engine, dimensions=dim if engine == 'vector' else None, mode=mode,
                  stage=stage, space=space, cutoff=cutoff)[0]
    def number(x):
        return '—' if x is None else f'{x:.2f}'

    lines = ['# Panoptikon v0.8 · Quanto basta per richiamare una Gestalt?', '',
             f"Figura fissa, nessun obiettivo, 512 sottoinsiemi dei nove indizi a ogni tappa. "
             f"Il confronto principale usa {dim} dimensioni e {len(result['seeds'])} codifiche. "
             f"Il riferimento simbolico è deterministico. La soglia è {THRESHOLD:.2f}.", '',
             '## Indizi necessari per il richiamo', '',
             'K50 è il numero minimo di indizi a partire dal quale almeno metà delle combinazioni '
             'attiva il gruppo, anche a tutti i livelli successivi. Più basso significa più facile da richiamare. '
             'I valori vettoriali sono medie dei K50 per codifica. Le tappe si accumulano da sinistra a destra.', '',
             '| Gruppo | Inizio | I.4 | I.5–6 | I.9–10 | I.11–12 | Simbolico finale |',
             '|---|---:|---:|---:|---:|---:|---:|']
    for name in PRIOR:
        values = [number(pick(s,name)['k50']) for s in STAGES]
        values.append(number(pick(STAGES[-1], name, engine='symbolic')['k50']))
        lines.append('| '+LABELS[name]+' | '+' | '.join(values)+' |')
    lines += ['', '## Controlli sulla memoria', '',
              'Media delle frequenze di attivazione sui dieci livelli di visibilità, con lo stesso peso per ogni livello. '
              'Le colonne riguardano lo stato finale. Il richiamo più frequente può essere aspecifico.', '',
              '| Gruppo | Congelata | Aggiornata | Associazioni ruotate | Uniforme | Senza propagazione |',
              '|---|---:|---:|---:|---:|---:|']
    for name in PRIOR:
        values = [f"{pick(STAGES[-1], name, m)['area']:.1%}" for m in
                  ('frozen','learned','shuffled','uniform','no_recurrence')]
        lines.append('| '+LABELS[name]+' | '+' | '.join(values)+' |')
    lines += ['', '## Effetto immediato delle lezioni', '',
              'Per ciascuna tappa si calcola il cambiamento medio di punteggio sui 512 sottoinsiemi. '
              'Si sottrae la variazione dei gruppi estranei da quella dei gruppi menzionati nelle lezioni. '
              'Un numero positivo indica un richiamo più selettivo dei gruppi menzionati. È una misura '
              'esplorativa aggiunta dopo la prima prova. Non costituisce una validazione indipendente delle etichette.', '',
              '| Dopo | Aggiornata | Associazioni ruotate | Uniforme | Senza propagazione | Simbolico |',
              '|---|---:|---:|---:|---:|---:|']
    contrasts = {(r['stage'],r['engine'],r['mode']): r['contrast'] for r in result['specificity']
                 if r['dimensions'] in (dim,None)}
    for stage in STAGES[1:]:
        values = [contrasts[stage,'vector',m] for m in ('learned','shuffled','uniform','no_recurrence')]
        values.append(contrasts[stage,'symbolic','learned'])
        lines.append('| '+stage+' | '+' | '.join(f'{v:+.3f}' for v in values)+' |')
    lines += ['', '## Prova inversa di I.6', '',
              'Lettura supplementare con lati incidenti e base intera, con o senza la marcatura di uguaglianza '
              'degli angoli alla base. La configurazione marcata ripete gli indizi di una lezione. '
              'La misura verifica il richiamo del ricordo. Il trasferimento a una prova inedita resta da verificare.', '',
              '| Punteggio dell’opposizione | Prima | I.4 | I.5–6 | I.9–10 | I.11–12 |',
              '|---|---:|---:|---:|---:|---:|']
    for kind in ('vector','symbolic'):
        selected = [s for s in result['reverse_probe'] if s['engine']==kind and s['dimensions'] in (None, dim)]
        for key,label in [('with_mark','con marcatura'),('without_mark','senza marcatura')]:
            series = [mean(s['scores'][i][key] for s in selected) for i in range(len(STAGES))]
            engine = 'Vettori' if kind == 'vector' else 'Simbolico'
            lines.append('| '+engine+' '+label+' | '+' | '.join(f'{v:.3f}' for v in series)+' |')
    lines += ['', '## Indizi contrari', '',
              'Sono incluse solo le 256 combinazioni in cui è visibile l’indizio cambiato. '
              'Nello scaleno AC e BC sono disuguali. Nel deltoide i raggi DA e DB non sono opposti. '
              'Una domanda può essere richiamata anche se la risposta geometrica è negativa. '
              'La differenza fra richiamo sul caso compatibile e sul controllo misura la separazione.', '',
              '| Figura di controllo | Gruppo | Compatibile, fine | Controllo, fine | Separazione iniziale | Separazione finale |',
              '|---|---|---:|---:|---:|---:|']
    controls = {(r['scene'], r['space'], r['stage']): r for r in result['controls']
                if r['engine']=='vector' and r['dimensions']==dim and r['mode']=='learned'}
    for (scene, name, stage), row in controls.items():
        if stage == STAGES[-1]:
            initial = controls[scene, name, STAGES[0]]
            title = 'Scaleno' if scene == 'scalene_bisector' else 'Deltoide'
            lines.append(f"| {title} | {LABELS[name]} | {row['compatible']:.1%} | {row['contradicted']:.1%} | "
                         f"{initial['separation']:.1%} | {row['separation']:.1%} |")
    lines += ['', '## Sensibilità alla soglia e confronto simbolico', '',
              'K50 medio dei cinque gruppi all’inizio e dopo l’ultima tappa.', '',
              '| Soglia | Vettori, inizio | Vettori, fine | Simbolico, inizio | Simbolico, fine |',
              '|---:|---:|---:|---:|---:|']
    for cutoff in result['cutoffs']:
        vals = [mean(pick(s,n,engine=e,cutoff=cutoff)['k50'] for n in PRIOR
                     if pick(s,n,engine=e,cutoff=cutoff)['k50'] is not None)
                for e in ('vector','symbolic') for s in (STAGES[0], STAGES[-1])]
        lines.append(f'| {cutoff:.2f} | '+' | '.join(number(x) for x in vals)+' |')
    lines += ['', 'Accordo sulla decisione di attivazione finale nei 512 sottoinsiemi, mediato su gruppi e codifiche.', '']
    for d in result['dimensions']:
        value = mean(r['agreement'] for r in result['agreement'] if r['dimensions']==d)
        lines.append(f'- {d} dimensioni, accordo {value:.2%}.')
    lines += ['', '## Che cosa cambia se guardiamo i settori in D?', '',
              'I quattro indizi sono i lati AC e BC, la loro uguaglianza, il segmento CD e '
              'l’allineamento di A, D e B. Nella seconda vista si aggiungono i settori adiacenti in D. '
              'La prima vista è stata scelta dopo la prova per illustrare una progressione particolarmente chiara. '
              'Qui si usa la codifica vettoriale con seed 0. Le domande sono predisposte nel vocabolario.', '',
              '| Dopo | Quattro indizi | Con i settori in D |', '|---|---|---|']
    for sample in example['vector']:
        cells = [', '.join(LABELS[k] for k in sample[field]['questions']) or 'Nessuna'
                 for field in ('without_foot_sectors', 'response')]
        lines.append('| '+sample['stage']+' | '+' | '.join(cells)+' |')
    lines += ['', '## Limiti di interpretazione', '',
              'L’aumento di attivazione rispetto alla memoria congelata è favorito dalla regola di aggiornamento, '
              'che aggiunge supporto positivo. Le associazioni ruotate e la memoria uniforme aiutano a controllare '
              'se l’aumento segue il contenuto delle lezioni. La sola discesa del K50 non dimostra apprendimento selettivo.', '',
              'Il modello riceve sette episodi annotati e una grammatica percettiva esplicita. Le prove misurano il richiamo '
              'di cinque strutture già rappresentabili. Non misurano la scoperta autonoma delle proposizioni né le intenzioni '
              'storiche di Euclide. I seed rappresentano codifiche della stessa figura. Le maschere sono sovrapposte e '
              'non costituiscono campioni indipendenti.', '',
              'Il confronto simbolico usa le stesse associazioni e regole di propagazione. Cambia la somiglianza tra '
              'ruoli distinti, esattamente nulla nel riferimento simbolico. L’accordo non misura velocità o costo in memoria.', '',
              '[Protocollo](../README.md) · [Vista interattiva da scaricare](explore.html) · '
              '[Dati e maschere](contract.json) · [Profili completi](results.json) · [Traccia](trace.json)']
    return '\n'.join(lines)+'\n'


def viewer(data, result):
    # The browser reads actual per-mask states from Python. No client-side reimplementation.
    import base64
    dim = max(result['dimensions'])
    payload = {'stages': STAGES, 'labels': list(LABELS.values()), 'threshold': THRESHOLD,
               'dimensions': dim, 'samples': {}}
    for model_name, matcher in [('vector', Matcher(dim,0)), ('symbolic', Matcher(symbolic=True))]:
        for case, scene in data['scenes'].items():
            model = Attention(matcher)
            encoded = bytearray()
            for group in LESSONS:
                for lesson in group:
                    model.observe(lesson)
                for bits in range(512):
                    visible = {key: scene['cues'][key] for i,key in enumerate(FEATURES) if bits & (1<<i)}
                    for score in model.read(visible):
                        # Basis points and an explicit activation bit preserve threshold decisions.
                        packed = round(score*10000) + (16384 if score >= THRESHOLD else 0)
                        encoded.extend(packed.to_bytes(2,'little'))
            payload['samples'][model_name+'_'+case] = base64.b64encode(encoded).decode()
    template = Path(__file__).with_name('viewer.html').read_text(encoding='utf-8')
    return template.replace('__RESULTS__',json.dumps(payload,ensure_ascii=False,separators=(',',':')))
