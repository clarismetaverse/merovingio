"""Paired local exploration, controlled consolidation, and transfer to fresh episodes."""
from __future__ import annotations

import argparse
from collections import defaultdict
from dataclasses import asdict
from hashlib import sha256
import json
from pathlib import Path
from statistics import mean

from ..vector_blends.engine import VectorBlendMemory
from ..vector_blends.memory import memory_digest
from ..vector_blends.workspace import angle
from .consolidate import consolidate, export_experience
from .explore import explore
from .memory import ElementMemory, digest
from .scenes import episode, transfer


def address_recall(memory, arm):
    expected = {(m.group, m.role) for m in memory.records if m.element == arm}
    rows = memory.recall(arm)
    k = len(expected)
    # Strict boundary. An unresolved tie at k is never counted as a hit.
    return (set((r['group'], r['role']) for r in rows[:k]) == expected
            and (k == len(rows) or rows[k-1]['score'] > rows[k]['score']))


def run(dimensions=(512, 2048, 8192), seeds=16, variants=8, budget=2, seed_start=0):
    if min(seeds, variants, budget) < 1:
        raise ValueError('positive seeds, variants and budget required')
    trials, transfer_trials, traces, capacity = [], [], {}, []
    for dim in dimensions:
        for seed in range(seed_start, seed_start+seeds):
            model = VectorBlendMemory(dim, seed)
            for variant in range(variants):
                # Transfer has one fixed, independently checked source episode per codebook.
                for case, distractors in [('bisector_complete', 0), ('bisector_complete', 2),
                                          ('scalene_bisector', 2), ('kite', 2)]:
                    world, n = episode(case, variant, distractors)
                    before = digest(asdict(world))
                    example = dim == max(dimensions) and seed == seed_start and variant == 0
                    data = explore(world, model, 100*seed+variant, budget, trace=True)
                    expected = {angle(n['A'], n['D'], n['C']), angle(n['B'], n['D'], n['C'])}
                    for mode, outcome in data['results'].items():
                        bridge = outcome['bridge']
                        memory = ElementMemory.load(outcome['snapshot'])
                        arm = data['first']['arm']
                        result = {'dim': dim, 'seed': seed, 'variant': variant, 'case': case,
                                  'distractors': distractors, 'mode': mode, 'moves': outcome['moves'],
                                  'candidates': data['candidate_count'], 'first_ties': outcome['initial_ties'],
                                  'formed': any(set(pair['parts']) == expected for pair in outcome['formed']),
                                  'asked': bool(bridge and bridge['question'] and
                                                set(bridge['question']['members']) == expected),
                                  'witness': False, 'reopened': None, 'all_arm_roles': None}
                        if bridge:
                            group = bridge['structure']
                            result['reopened'] = group['shared_roles'] == group['reopened_roles']
                            witness = consolidate(world, memory, bridge['group'])
                            result['witness'] = bool(witness)
                            if mode == 'vector':
                                result['all_arm_roles'] = address_recall(memory, arm)
                                if example:
                                    data['after_check'] = memory.snapshot()
                                    data['checked_witness'] = witness
                                    data['vector_after_check'] = digest(memory.vector(arm))
                                    data['reverse_after_check'] = memory.recall(arm)
                        trials.append(result)
                    assert before == digest(asdict(world))
                    if example:
                        traces[case+'_'+str(distractors)] = {'evaluation_labels': n,
                            'initial_workspace': asdict(world), 'run': data}
            # Separate held-out source, no evaluation outcomes carried into the next ranking.
            source, _ = episode('bisector_complete', 900, 0)
            steps = explore(source, model, seed, 5, trace=True)
            selected = steps['results']['vector']
            memory = ElementMemory.load(selected['snapshot'])
            witness = consolidate(source, memory, selected['bridge']['group'])
            experience = export_experience(steps['initial'], memory, witness)
            for variant in range(variants):
                for condition in ('complete', 'partial', 'ambiguous'):
                    data = transfer(model, experience, variant, condition)
                    if dim == max(dimensions) and seed == seed_start and variant == 0:
                        traces['transfer_'+condition] = {'experience': experience, 'trial': data}
                    for mode, row in data['results'].items():
                        transfer_trials.append({'dim': dim, 'seed': seed, 'variant': variant, 'case': condition,
                                                'mode': mode, 'only': row['only_target'], 'ties': row['top_count'],
                                                'included': row['includes_target'], 'accessed': experience['accessed'],
                                                'roles_intact': data['input_roles'] == data['decoded_roles']})
            # Stress test on the very same segment, with synthetic competing roles.
            arm = witness['common_side']
            for load in (0, 4, 16, 64):
                loaded = ElementMemory.load(memory.snapshot())
                for i in range(load):
                    loaded.record(f'load{i}', {'kind': 'synthetic', 'index': i},
                                  [('participant', arm), ('other', 'unrelated')], 'observed', 'stress_test')
                capacity.append({'dim': dim, 'seed': seed, 'extra': load,
                                 'all_recovered': address_recall(loaded, arm)})
        print(f'Completed {dim}', flush=True)

    def aggregate(rows, keys, fields):
        grouped = defaultdict(list)
        for row in rows:
            grouped[tuple(row[k] for k in keys)].append(row)
        output = []
        for key, items in grouped.items():
            entry = dict(zip(keys, key))
            entry['n'] = len(items)
            for field in fields:
                values = [i[field] for i in items if i[field] is not None]
                entry[field] = mean(values) if values else None
            output.append(entry)
        return output

    here = Path(__file__).parent
    dependencies = sorted(p for p in here.glob('*.py') if not p.name.startswith('test_'))
    dependencies += [here.parent/'vector_blends'/name for name in ('engine.py','memory.py','workspace.py','scenes.py')]
    dependencies.append(here.parent/'vector_composition/core.py')
    hashes = {p.relative_to(here.parent).as_posix(): sha256(p.read_bytes()).hexdigest() for p in dependencies}
    return {'experiment': 'generative_memory_v0.7', 'dimensions': list(dimensions), 'seeds': seeds,
            'variants': variants, 'budget': budget, 'source_sha256': hashes, 'seed_start': seed_start,
            'original_memory_sha256': memory_digest(model.spaces),
            'exploration': aggregate(trials, ['dim','case','distractors','mode'],
                                     ['formed','asked','moves','witness','reopened','all_arm_roles']),
            'transfer': aggregate(transfer_trials, ['dim','case','mode'], ['only','ties','included','roles_intact','accessed']),
            'capacity': aggregate(capacity, ['dim','extra'], ['all_recovered']),
            'trials': trials, 'transfer_trials': transfer_trials, 'capacity_trials': capacity}, traces


def report(result):
    dim = max(result['dimensions'])
    lines = ['# Panoptikon v0.7 · Formazione e memoria dei Generic Spaces', '',
             f"Ogni condizione usa {result['seeds']} codifiche dal seed {result['seed_start']} e {result['variants']} varianti della figura. "
             f"Il sistema dispone di {result['budget']} aperture dopo il fuoco iniziale. "
             f"Le tabelle principali riportano {dim} dimensioni.", '',
             '## Formazione della seconda coppia angolare', '',
             'Ogni riga misura quante volte il sistema ha formato la coppia in D e ha posto la domanda sulla sua uguaglianza. '
             'La verifica SAS avviene solo alla fine. Il conteggio delle mosse include i tentativi senza esito.', '',
             '| Figura | Concorrenti | Memoria | Gruppo in D | Domanda | Mosse medie | Verifica SAS |',
             '|---|---:|---|---:|---:|---:|---:|']
    for r in result['exploration']:
        if r['dim'] == dim and (r['case'] == 'bisector_complete' or r['mode'] == 'vector'):
            lines.append(f"| {r['case']} | {r['distractors']} | {r['mode']} | {r['formed']:.1%} | {r['asked']:.1%} | {r['moves']:.2f} | {r['witness']:.1%} |")
    lines += ['', '## Richiamo su tre figure nuove', '',
              'La misura distingue una selezione univoca dalla presenza fra i primi. Nel caso ambiguo le due figure con '
              'premesse incomplete sono indistinguibili dai ruoli forniti. Una parità fra loro è l’esito prudente.', '',
              '| Dati | Metodo | Isoscele unico primo | Isoscele fra i primi | Primi a pari merito, media |',
              '|---|---|---:|---:|---:|']
    for r in result['transfer']:
        if r['dim'] == dim:
            lines.append(f"| {r['case']} | {r['mode']} | {r['only']:.1%} | {r['included']:.1%} | {r['ties']:.2f} |")
    lines += ['', '## Interferenza fra appartenenze', '',
              'Recupero di tutti i ruoli di CD fra i primi k indirizzi, con k pari al numero reale di ruoli. '
              'Il test conosce k solo per misurare il recupero. Le appartenenze aggiuntive sono sintetiche.', '',
              '| Dimensioni | Appartenenze aggiunte | Recupero completo |', '|---:|---:|---:|']
    lines += [f"| {r['dim']} | {r['extra']} | {r['all_recovered']:.1%} |" for r in result['capacity']]
    lines += ['', '## Come interpretare le prove', '',
              'Il gruppo in D viene composto solo quando il sistema apre un raggio. La scelta di cercare lo stesso ruolo '
              'e la regola di composizione locale sono esplicite. Un percorso diretto lungo il segmento e un indice '
              'simbolico offrono controlli forti. Il vantaggio rispetto alla memoria congelata da solo non stabilisce '
              'una superiorità dei vettori.', '',
              'Il controllo scaleno può produrre una domanda falsa. Il quadrilatero a forma di aquilone (kite) '
              'permette un collegamento fra angoli senza produrre un angolo piatto. In entrambi i casi il controllo '
              'specifico per mediana e altezza non autorizza il consolidamento.', '',
              'Nel trasferimento il codice confronta i ruoli estratti prima della verifica con quelli disponibili '
              'in figure nuove. Il controllo vector_flat mantiene la stessa struttura di vector_signed e '
              'assegna codici indipendenti a uguaglianza e disuguaglianza. Il metodo vector_signed associa codici opposti '
              'e omette i campi ignoti. Il metodo vector_evidence aggiunge alla somiglianza un confronto esplicito fra '
              'premesse assenti e contrarie. Entrambe le varianti sono esplorative e sono state introdotte dopo i primi controlli. '
              'Le figure rinominate possono avere identica descrizione astratta. I seed misurano la variabilità '
              'della codifica e non sono nuove proposizioni.', '',
              'Il controllo finale è specifico per la costruzione SAS qui studiata. Non viene eseguito un dimostratore '
              'generale. Pesi e soglie sono dichiarati nel [protocollo](../README.md).']
    return '\n'.join(lines)+'\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dimensions', nargs='+', type=int, default=[512, 2048, 8192])
    parser.add_argument('--seeds', type=int, default=16)
    parser.add_argument('--seed-start', type=int, default=0)
    parser.add_argument('--variants', type=int, default=8)
    parser.add_argument('--budget', type=int, default=2)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result, traces = run(args.dimensions, args.seeds, args.variants, args.budget, args.seed_start)
    args.output.mkdir(exist_ok=True, parents=True)
    for name, value in {'results': result, **{'trace_'+k: v for k, v in traces.items()}}.items():
        (args.output/(name+'.json')).write_text(json.dumps(value, ensure_ascii=False,
            indent=None if name == 'results' else 2)+'\n', encoding='utf-8', newline='\n')
    (args.output/'REPORT.md').write_text(report(result), encoding='utf-8', newline='\n')


if __name__ == '__main__':
    main()
