"""Reproducible, offline representation experiment; annotations stay outside ranking."""

from __future__ import annotations

import argparse
from collections import defaultdict
from dataclasses import asdict, replace
from hashlib import sha256
import json
from math import hypot
from pathlib import Path
from statistics import mean

from core import BinaryVSA, Edge, Group, Workspace, compose_alignment, extract_groups, rank_groups, symbolic_rank


def scene(kind: str = 'isosceles') -> Workspace:
    cx = .7 if kind == 'scalene' else 0.
    left, right = hypot(cx+2, 3), hypot(cx-2, 3)
    # Construct the angle-bisector intersection using the sum of unit ray directions.
    direction_x = (-2-cx)/left + (2-cx)/right
    direction_y = -3/left - 3/right
    dx = cx + (-3/direction_y)*direction_x
    if kind == 'arbitrary_cevian':
        dx = .8
    points = {'A': (-2., 0.), 'B': (2., 0.), 'C': (cx, 3.), 'D': (dx, 0.),
              'P': (6., 0.), 'Q': (10., 0.), 'R': (8., 3.), 'S': (8., 0.)}
    edges = [Edge('A', 'C', 'triangle'), Edge('B', 'C', 'triangle'),
             Edge('A', 'D', 'base'), Edge('D', 'B', 'base'), Edge('C', 'D', 'construction_0'),
             Edge('P', 'R', 'other_triangle'), Edge('Q', 'R', 'other_triangle'),
             Edge('P', 'S', 'other_base'), Edge('S', 'Q', 'other_base'), Edge('R', 'S', 'construction_1')]
    return Workspace(points, edges)


def corruption_control(source: Group) -> Group:
    features = dict(source.features)
    features['whole'], features['partitioner'] = features['partitioner'], features['whole']
    return replace(source, id='synthetic_role_swap', features=features)


def prepare_case(case: str) -> tuple[Workspace, Group, list[Group], set[str], dict]:
    kind = case if case in ('scalene', 'arbitrary_cevian') else 'isosceles'
    workspace = scene(kind)
    focus, target = 'C', 'D'
    if case == 'renamed_rotated_reflected':
        names = {old: new for old, new in zip(workspace.points, ('u7', 'u2', 'u9', 'u1', 'u6', 'u3', 'u8', 'u0'))}
        workspace = workspace.transformed(angle=1.234, reflect=True, scale=2.7, rename=names)
        focus, target = names[focus], names[target]
    groups = extract_groups(workspace)
    source = next(g for g in groups if g.center == focus and len(g.interior) == 1)
    if case == 'construction_removed':
        # Source is retained episodic memory. Current graph no longer contains CD.
        workspace = Workspace(dict(workspace.points), [e for e in workspace.edges if e.event != 'construction_0'])
        groups = extract_groups(workspace)
    if case == 'alternative_target_event':
        # Controlled provenance annotation intervention, not a new geometric scene.
        groups = [replace(g, generator_events=('independent_construction',))
                  if g.center == target and g.interior else g for g in groups]
    targets = {g.id for g in groups if g.center == target and len(g.interior) == 1}
    candidates = groups + [corruption_control(source)]
    metadata = {'focus_center': focus, 'evaluation_target_center': target,
                'source_is_retained_memory': case == 'construction_removed',
                'provenance_intervention': case == 'alternative_target_event',
                'synthetic_control': 'synthetic_role_swap',
                'target_equality_inferred_by_ranker': False}
    return workspace, source, candidates, targets, metadata


def tied_best(rows: list[dict]) -> set[str]:
    if not rows:
        return set()
    return {row['group_id'] for row in rows if abs(row['attention_score']-rows[0]['attention_score']) < 1e-12}


def run(dimensions: list[int], seeds: list[int]) -> dict:
    cases = ['isosceles', 'renamed_rotated_reflected', 'scalene', 'arbitrary_cevian',
             'construction_removed', 'alternative_target_event']
    rows = []
    example = None
    for dimension in dimensions:
        for seed in seeds:
            vsa = BinaryVSA(dimension, seed)
            for case in cases:
                workspace, source, candidates, targets, metadata = prepare_case(case)
                vocab = {value for group in candidates for value in group.features.values()}
                # Extra primitive filler distractors; no full-configuration memory.
                vocab.update(('segment', 'point_pair', 'segment_parts', 'plane', 'circle', '3', '4'))
                source_vector = vsa.encode(source.features)
                recovered = {role: vsa.open_role(source_vector, role, vocab) for role in source.features}
                role_hits = sum(ranking[0]['filler'] == source.features[role] and
                                (len(ranking) == 1 or ranking[0]['similarity'] > ranking[1]['similarity'])
                                for role, ranking in recovered.items())
                conditions = {
                    'bound_vectors': rank_groups(source, candidates, vsa),
                    'unbound_bag': rank_groups(source, candidates, vsa, bind_roles=False),
                    'no_genealogy': rank_groups(source, candidates, vsa, use_genealogy=False),
                    'symbolic_features': symbolic_rank(source, candidates),
                }
                for condition, ranking in conditions.items():
                    top = tied_best(ranking)
                    rows.append({'dimensions': dimension, 'seed': seed, 'case': case, 'condition': condition,
                                 'target_present': bool(targets), 'target_unique_first': len(top) == 1 and bool(top & targets),
                                 'target_among_tied_first': bool(top & targets), 'top_tie_count': len(top),
                                 'corrupted_roles_among_first': 'synthetic_role_swap' in top,
                                 'roles_recovered': role_hits if condition == 'bound_vectors' else None,
                                 'role_count': len(source.features), 'top_score': ranking[0]['attention_score']})
                if dimension == max(dimensions) and seed == seeds[0] and case == 'isosceles':
                    ranking = conditions['bound_vectors']
                    selected = next(g for g in candidates if g.id == ranking[0]['group_id'])
                    example = {'input_workspace': asdict(workspace), 'annotations': metadata,
                               'source': asdict(source), 'candidates': [asdict(g) for g in candidates],
                               'ranking': ranking, 'role_recovery': recovered,
                               'alignment': compose_alignment(source, selected, vsa, [
                                   {'predicate': 'equal_measure', 'role': 'parts',
                                    'provenance': 'source_angle_bisection_construction'}])}
    buckets = defaultdict(list)
    for row in rows:
        buckets[(row['dimensions'], row['case'], row['condition'])].append(row)
    summary = []
    for (dimension, case, condition), trials in buckets.items():
        summary.append({'dimensions': dimension, 'case': case, 'condition': condition, 'trials': len(trials),
                        'target_present': trials[0]['target_present'],
                        'unique_target_rate': mean(r['target_unique_first'] for r in trials),
                        'target_top_set_rate': mean(r['target_among_tied_first'] for r in trials),
                        'mean_top_ties': mean(r['top_tie_count'] for r in trials),
                        'corruption_top_set_rate': mean(r['corrupted_roles_among_first'] for r in trials),
                        'role_recovery_rate': (sum(r['roles_recovered'] for r in trials) /
                                               sum(r['role_count'] for r in trials)) if condition == 'bound_vectors' else None})
    hashes = {name: sha256((Path(__file__).parent/name).read_bytes()).hexdigest()
              for name in ('core.py', 'benchmark.py')}
    return {'experiment': 'vector_composition_v0.4', 'model_calls': 0, 'training': None,
            'dimensions': dimensions, 'seeds': seeds, 'source_sha256': hashes,
            'weights': {'structure': .8, 'genealogy': .2},
            'scores_are_probabilities': False,
            'full_generic_space_memory': [], 'formal_certifications': [],
            'summary': summary, 'trials': rows, 'example': example}


def markdown_report(result: dict) -> str:
    dimension = max(result['dimensions'])
    lines = ['# Esperimento di composizione vettoriale v0.4', '',
             f"Esecuzione locale: {len(result['seeds'])} seed per condizione; dimensioni {result['dimensions']}.",
             'Nessun addestramento o chiamata Jev. Similarità e priorità sono punteggi, non probabilità.', '',
             f'## Risultati a {dimension} dimensioni', '',
             '| Caso | Condizione | D primo senza parità | Candidati primi, media | Recupero ruoli |',
             '|---|---|---:|---:|---:|']
    for row in result['summary']:
        if row['dimensions'] != dimension:
            continue
        accuracy = f"{row['unique_target_rate']:.0%}" if row['target_present'] else 'bersaglio assente'
        recovery = f"{row['role_recovery_rate']:.0%}" if row['role_recovery_rate'] is not None else '—'
        lines.append(f"| {row['case']} | {row['condition']} | {accuracy} | {row['mean_top_ties']:.2f} | {recovery} |")
    lines += ['', '## Interpretazione e limiti', '',
              'La grammatica percettiva e i ruoli sono dichiarati a mano. Il sistema ricava dal grafo i settori angolari e le loro partizioni, poi confronta codifiche composizionali. Non apprende autonomamente che cosa sia una partizione.',
              'Il Generic Space completo C–D non è in memoria: la mappa dei ruoli comuni viene costruita dopo il confronto. Il fuoco iniziale in C è fornito all’esperimento.',
              'Il controllo scaleno e quello con ceviana arbitraria possono mantenere la stessa analogia strutturale. Nessuna uguaglianza o perpendicolarità viene certificata dal confronto.',
              'Il baseline simbolico dispone degli stessi ruoli e della stessa genealogia. Il suo risultato va confrontato con quello vettoriale prima di attribuire ai vettori un vantaggio di selezione.',
              'La rimozione della genealogia lascia analoghi strutturali equivalenti. Le parità sono registrate e non risolte usando ordine, nomi o risposta attesa.',
              'Con genealogie indipendenti, il rumore fra codifiche può rompere arbitrariamente una parità (caso alternative_target_event). Una preferenza risultante non equivale a evidenza cognitiva; il prototipo non implementa ancora astensione o incertezza calibrata.',
              'Il controllo di scambio dei ruoli è una corruzione sintetica della rappresentazione, non una seconda figura geometricamente realizzata.',
              'I seed variano la codifica, non generano nuovi problemi geometrici. La composizione conserva i riferimenti esatti nel grafo e recupera i figli confrontandoli con i vettori noti: non è una decodifica senza memoria.',
              'I risultati dimostrano al più il funzionamento della rappresentazione su queste scene; non dimostrano generalizzazione cognitiva, una teoria psicologica o il funzionamento di Jev.',
              '', '## Provenienza del codice', '']
    lines += [f'- `{name}`: `{digest}`' for name, digest in result['source_sha256'].items()]
    return '\n'.join(lines) + '\n'


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dimensions', nargs='+', type=int, default=[128, 512, 2048, 8192])
    parser.add_argument('--seeds', type=int, default=32)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if args.seeds < 1:
        parser.error('--seeds must be positive')
    result = run(args.dimensions, list(range(args.seeds)))
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output/'results.json').write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding='utf-8')
    (args.output/'REPORT.md').write_text(markdown_report(result), encoding='utf-8')
    print(json.dumps({'trials': len(result['trials']), 'output': str(args.output),
                      'summary': [r for r in result['summary'] if r['dimensions'] == max(args.dimensions)
                                  and r['case'] == 'isosceles']}, indent=2))


if __name__ == '__main__':
    main()
