"""Paired intervention on goals; workspace, candidate pool and memory stay fixed."""

from __future__ import annotations

import argparse
from collections import defaultdict
from dataclasses import asdict
from hashlib import sha256
import json
from pathlib import Path
from statistics import mean

from NMerovingio.experiments.vector_blends.engine import top_set
from NMerovingio.experiments.vector_blends.memory import memory_digest
from NMerovingio.experiments.vector_blends.scenes import make_case
from .attention import GoalAttention, focus_key, workspace_digest
from .protocol import CASES, MODES, expected_parts, goals, is_target


def signature(row: dict) -> str:
    return json.dumps([asdict(row['alignment']), row['memory'], row['task'].data(),
                       row['port']['angle_role'], row['port']['side_role']], sort_keys=True)


def run(dimensions: list[int], seeds: list[int], variants: int) -> dict:
    trials, paired, sensitivity, examples = [], [], [], {}
    memory_hash = None
    for dimension in dimensions:
        for seed in seeds:
            model = GoalAttention(dimension, seed)
            memory_hash = memory_digest(model.memory.spaces)
            for case in CASES:
                for variant in range(variants):
                    world, annotation = make_case(case, variant)
                    initial_hash = workspace_digest(world)
                    pool = model.prepare(world, ('partition',))
                    requested = goals(annotation['point_names'])
                    expected = expected_parts(annotation['point_names'])
                    main_tops, blind_tops = [], []
                    example_rows = []
                    for goal in requested:
                        for mode in MODES:
                            rows = model.rank(pool, goal, mode)
                            best = top_set(rows)
                            target = [is_target(row, goal, expected[goal.label]) for row in best]
                            primary_source = [row['memory'] == 'SAS_shared_side'
                                              and row['alignment'].left.center == annotation['point_names']['C']
                                              and row['alignment'].right.center == annotation['point_names']['C'] for row in best]
                            trials.append({'dimensions': dimension, 'seed': seed, 'variant': variant,
                                           'case': case, 'goal': goal.label, 'mode': mode,
                                           'all_top_on_target': all(target), 'target_in_top': any(target),
                                           'top_candidates': len(best),
                                           'top_focus_count': len({focus_key(row['partition']) for row in best}),
                                           'all_top_original_SAS_binding': all(primary_source),
                                           'top_memories': sorted({row['memory'] for row in best}),
                                           'relation_statuses': sorted({row['relation_status'] for row in best}),
                                           'best_score': rows[0]['score'],
                                           'opening_errors': len(model.opening_errors)})
                            if mode == 'full':
                                main_tops.append(best)
                            if mode == 'without_goal':
                                blind_tops.append({signature(row) for row in best})
                            if dimension == max(dimensions) and seed == seeds[0] and variant == 0:
                                example_rows.append({'mode': mode, 'goal_label': goal.label,
                                                     'top_candidate_count': len(best),
                                                     'top_focus_count': len({focus_key(row['partition']) for row in best}),
                                                     'top_memories': sorted({row['memory'] for row in best}),
                                                     'representative_is_arbitrary_when_tied': len(best) > 1,
                                                     'representative': model.describe(best[0], goal, world)})
                        if case == 'bisector_complete':
                            for weight in (.25, .5, .75):
                                best = top_set(model.rank(pool, goal, 'full', goal_weight=weight))
                                sensitivity.append({'dimensions': dimension, 'seed': seed, 'variant': variant,
                                                    'goal': goal.label, 'goal_weight': weight,
                                                    'all_top_on_target': all(is_target(row, goal, expected[goal.label]) for row in best),
                                                    'top_candidates': len(best)})
                    final_hash = workspace_digest(world)
                    final_memory = memory_digest(model.memory.spaces)
                    assert initial_hash == final_hash, 'goal intervention mutated the workspace'
                    assert final_memory == memory_hash, 'goal intervention mutated generic memory'
                    focused_sets = [{focus_key(row['partition']) for row in best} for best in main_tops]
                    source_sets = [{(row['alignment'], row['memory']) for row in best} for best in main_tops]
                    paired.append({'dimensions': dimension, 'seed': seed, 'case': case, 'variant': variant,
                                   'workspace_before_sha256': initial_hash, 'workspace_after_sha256': final_hash,
                                   'generic_memory_sha256': memory_hash, 'candidate_pool_size': len(pool),
                                   'three_distinct_single_foci': all(len(items) == 1 for items in focused_sets)
                                                               and len(set.union(*focused_sets)) == 3,
                                   'same_source_binding_across_goals': source_sets[0] == source_sets[1] == source_sets[2],
                                   'without_goal_invariant': blind_tops[0] == blind_tops[1] == blind_tops[2]})
                    if dimension == max(dimensions) and seed == seeds[0] and variant == 0:
                        examples[case] = {'fixed_workspace': asdict(world), 'workspace_sha256': initial_hash,
                                          'fixed_generic_memory_sha256': memory_hash,
                                          'goal_input_point_names': annotation['point_names'],
                                          'goals': [asdict(goal) for goal in requested],
                                          'candidate_pool_size': len(pool), 'active_history': ['partition'],
                                          'comparisons': example_rows}
        print(f'Completed {dimension} dimensions', flush=True)
    buckets = defaultdict(list)
    for row in trials:
        buckets[(row['dimensions'], row['case'], row['goal'], row['mode'])].append(row)
    summary = []
    for (dimension, case, goal, mode), items in buckets.items():
        summary.append({'dimensions': dimension, 'case': case, 'goal': goal, 'mode': mode, 'trials': len(items),
                        'exclusive_target_rate': mean(row['all_top_on_target'] for row in items),
                        'target_in_top_rate': mean(row['target_in_top'] for row in items),
                        'mean_top_candidates': mean(row['top_candidates'] for row in items),
                        'mean_top_foci': mean(row['top_focus_count'] for row in items),
                        'original_SAS_binding_rate': mean(row['all_top_original_SAS_binding'] for row in items),
                        'opening_errors': sum(row['opening_errors'] for row in items)})
    here = Path(__file__).parent
    source_paths = [here/name for name in ('attention.py', 'protocol.py', 'benchmark.py')]
    source_paths += [here.parent/'vector_blends'/name for name in ('memory.py', 'engine.py', 'workspace.py', 'scenes.py')]
    source_paths.append(here.parent/'vector_composition/core.py')
    hashes = {str(path.relative_to(here.parent)).replace('\\', '/'): sha256(path.read_bytes()).hexdigest()
              for path in source_paths}
    return {'experiment': 'vector_goal_attention_v0.6', 'dimensions': dimensions, 'seeds': seeds,
            'variants': variants, 'cases': list(CASES), 'modes': list(MODES),
            'generic_memory_sha256': memory_hash, 'source_sha256': hashes,
            'default_weights': {'goal': .5, 'blend_support': .4, 'history': .1},
            'goal_semantics_explicitly_defined': True, 'partition_grammar_explicitly_defined': True,
            'target_parts_supplied_to_ranker': False, 'model_calls': 0, 'formal_certifications': [],
            'scores_are_probabilities': False, 'summary': summary, 'paired_interventions': paired,
            'weight_sensitivity': sensitivity, 'trials': trials, 'examples': examples}


def report(result: dict) -> str:
    dimension = max(result['dimensions'])
    lines = ['# Tre obiettivi, stesso workspace e stessa memoria — v0.6', '',
             f"{len(result['paired_interventions'])} confronti abbinati; {len(result['trials'])} graduatorie principali. "
             f"Dimensioni {result['dimensions']}, {len(result['seeds'])} seed, {result['variants']} varianti per ciascuno dei tre casi.",
             'Il confronto principale usa il workspace della bisettrice già costruita. Due controlli usano la mediana dell’isoscele e la bisettrice dello scaleno, mantenendo ciascun workspace fisso fra i suoi tre obiettivi.', '',
             '## Le tre aperture nel caso principale', '',
             '| Obiettivo | Relazione focalizzata | Apertura nel blend SAS | Stato iniziale |',
             '|---|---|---|---|',
             '| Dividere la base | AD, DB | Angoli in C ↔ lati opposti AD, DB | Uguaglianza proposta |',
             '| Perpendicolarità | ∠ADC, ∠CDB | Angoli in D ↔ lati AC, BC; partizione dell’angolo piatto | Uguaglianza proposta, perpendicolarità non certificata |',
             '| Dividere l’angolo al vertice | ∠ACD, ∠DCB | Angoli in C ↔ lati AD, DB, con fuoco sugli angoli | Uguaglianza già fornita dalla bisettrice: riattivazione |', '',
             f'## Confronto principale a {dimension} dimensioni', '',
             '“Solo bersaglio” richiede che tutti i candidati primi focalizzino il gruppo richiesto. Le parità non vengono risolte tramite ordine o annotazioni di valutazione.', '',
             '| Obiettivo | Condizione | Solo bersaglio | Fuochi primi, media | Candidati primi, media | Binding SAS originale |',
             '|---|---|---:|---:|---:|---:|']
    for row in result['summary']:
        if row['dimensions'] == dimension and row['case'] == 'bisector_complete':
            lines.append(f"| {row['goal']} | {row['mode']} | {row['exclusive_target_rate']:.1%} | {row['mean_top_foci']:.1f} | {row['mean_top_candidates']:.1f} | {row['original_SAS_binding_rate']:.1%} |")
    lines += ['', '## Intervento abbinato e pesi', '']
    for case in CASES:
        rows = [r for r in result['paired_interventions'] if r['dimensions'] == dimension and r['case'] == case]
        lines += [f"- `{case}`: tre fuochi distinti in {mean(r['three_distinct_single_foci'] for r in rows):.1%}; "
                  f"stesso binding di origine nei tre obiettivi in {mean(r['same_source_binding_across_goals'] for r in rows):.1%}; "
                  f"graduatoria senza obiettivo invariata in {mean(r['without_goal_invariant'] for r in rows):.1%}."]
    for weight in (.25, .5, .75):
        rows = [r for r in result['weight_sensitivity'] if r['dimensions'] == dimension and r['goal_weight'] == weight]
        lines.append(f"- Peso obiettivo `{weight}`: fuoco esclusivo sul bersaglio in {mean(r['all_top_on_target'] for r in rows):.1%} nel caso principale.")
    lines += ['', 'Tutti i confronti verificano che hash del workspace e memoria dei Generic Spaces restino identici prima e dopo l’intervento sugli obiettivi.', '',
              '## Controlli geometrici', '',
              '| Caso | Obiettivo | Solo bersaglio, modello completo | Candidati primi, media |',
              '|---|---|---:|---:|']
    for row in result['summary']:
        if row['dimensions'] == dimension and row['case'] != 'bisector_complete' and row['mode'] == 'full':
            lines.append(f"| {row['case']} | {row['goal']} | {row['exclusive_target_rate']:.1%} | {row['mean_top_candidates']:.1f} |")
    paragraphs = [
        'Il risultato riguarda l’orientamento dell’attenzione dentro strutture già rappresentate. Nel caso principale può restare attivo lo stesso SAS con lato comune mentre cambia il sottogruppo aperto. Non occorre riscrivere il binding di origine per cambiare fuoco.',
        'La condizione goal_only verifica che riconoscere il gruppo richiesto è più semplice che scegliere anche il blend e la corrispondenza utili. Il caso without_goal verifica il contributo causale del vettore obiettivo alla selezione del fuoco.',
        'La semantica degli obiettivi e la grammatica delle partizioni sono esplicite: il sistema riceve operazione e oggetto intero, senza i due elementi di risposta, e genera i candidati prima di ricevere l’obiettivo. L’interpretazione della perpendicolarità attraverso due angoli adiacenti di un angolo piatto è fornita dall’architettura. Il suo apprendimento non è oggetto di questa prova.',
        'Ogni candidato espone una descrizione del compito che quella partizione permette di esplorare. Un indirizzo corrispondente all’obiettivo ha quindi la stessa codifica: un alto risultato di indirizzamento è atteso e non dimostra ragionamento geometrico autonomo, superiorità sui simboli o scoperta di nuove costruzioni.',
        'La storia attiva resta fissa e tutte e tre le partizioni del caso principale provengono dallo stesso evento. L’ablazione without_history misura questo limite: qui la genealogia non offre una distinzione aggiuntiva fra i tre fuochi. Il suo vantaggio richiederebbe una prova con costruzioni concorrenti.',
        'L’uguaglianza degli angoli al vertice è già una premessa nel workspace della bisettrice. Il relativo risultato è una riattivazione, non una nuova dimostrazione. Nel workspace della mediana la divisione della base è già nota e le relazioni angolari restano proposte.',
        'Nello scaleno il sistema può focalizzare la divisione della base o la perpendicolarità anche quando quelle proprietà sono false. Attenzione pertinente e verità della relazione sono misure separate. Nessuna relazione viene certificata o aggiunta alle premesse.',
        'La memoria iniziale contiene gli stessi quattro blend della v0.5, forniti esplicitamente. I pesi sono scelti a mano e i punteggi non sono probabilità calibrate. Il benchmark varia seed e figure entro tre famiglie; non esegue migliaia di dimostrazioni indipendenti.'
    ]
    lines += ['', '## Interpretazione e limiti', '']
    for paragraph in paragraphs:
        lines += [paragraph, '']
    lines += ['## Provenienza', '', f"Memoria dei Generic Spaces: `{result['generic_memory_sha256']}`.", '']
    lines += [f'- `{name}`: `{digest}`' for name, digest in result['source_sha256'].items()]
    return '\n'.join(lines)+'\n'


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dimensions', nargs='+', type=int, default=[512, 2048, 8192])
    parser.add_argument('--seeds', type=int, default=16)
    parser.add_argument('--variants', type=int, default=8)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if args.seeds < 1 or args.variants < 1:
        parser.error('seeds and variants must be positive')
    result = run(args.dimensions, list(range(args.seeds)), args.variants)
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output/'results.json').write_text(json.dumps(result, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    (args.output/'REPORT.md').write_text(report(result), encoding='utf-8')
    for case, example in result['examples'].items():
        (args.output/f'trace_{case}.json').write_text(json.dumps(example, indent=2, ensure_ascii=False), encoding='utf-8')
    print(json.dumps({'paired_comparisons': len(result['paired_interventions']),
                      'rankings': len(result['trials']), 'output': str(args.output)}, indent=2))


if __name__ == '__main__':
    main()
