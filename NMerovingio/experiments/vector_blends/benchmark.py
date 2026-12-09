"""Reproducible vector-first trials: blending, partial recall and opening."""

from __future__ import annotations

import argparse
from collections import defaultdict
from dataclasses import asdict
from hashlib import sha256
import json
from pathlib import Path
from random import Random
from statistics import mean

from .engine import VectorBlendMemory, attention_band, top_set
from .memory import Packet, memory_digest
from .scenes import CASES, make_case


def compatible(row: dict, annotation: dict) -> bool:
    binding = row['alignment']
    return (row['memory'] == annotation['expected_memory']
            and binding.left.center in annotation['acceptable_centers']
            and binding.right.center in annotation['acceptable_centers'])


def opening_check(memory: VectorBlendMemory) -> tuple[int, int]:
    hits = total = 0
    for parent in memory.encoder.bank:
        if isinstance(parent, Packet):
            for role, expected in parent.slots:
                value, score = memory.encoder.open(memory.encoder.vector(parent), role)
                hits += value == expected and score['ties'] == 1
                total += 1
    return hits, total


def noisy_memory_trials(memory: VectorBlendMemory, seed: int) -> list[dict]:
    rows = []
    dimension = memory.encoder.vsa.dimensions
    for fraction in (0., .05, .15, .30):
        for index, (name, value) in enumerate(memory.spaces.items()):
            rng = Random(10000*seed+100*index+int(fraction*100))
            bits = rng.sample(range(dimension), round(fraction*dimension))
            mask = sum(1 << bit for bit in bits)
            noisy = memory.encoder.vector(value) ^ mask
            scores = {key: memory.encoder.vsa.similarity(noisy, memory.encoder.vector(space))
                      for key, space in memory.spaces.items()}
            top = {key for key, score in scores.items() if score == max(scores.values())}
            hits = 0
            for role, expected in value.slots:
                decoded, stats = memory.encoder.open(noisy, role)
                hits += decoded == expected and stats['ties'] == 1
            rows.append({'dimensions': dimension, 'seed': seed, 'bit_flip_fraction': fraction,
                         'memory': name, 'unique_memory_recovered': top == {name},
                         'children_recovered': hits, 'children_total': len(value.slots)})
    return rows


def run(dimensions: list[int], seeds: list[int], variants: int) -> dict:
    rows, openings, noise, examples = [], [], [], {}
    for dimension in dimensions:
        for seed in seeds:
            memory = VectorBlendMemory(dimension, seed)
            hits, total = opening_check(memory)
            openings.append({'dimensions': dimension, 'seed': seed, 'recovered': hits, 'total': total})
            noise.extend(noisy_memory_trials(memory, seed))
            for case in CASES:
                for variant in range(variants):
                    world, annotation = make_case(case, variant)
                    ranking = memory.attend(world)
                    top = top_set(ranking)
                    active = attention_band(ranking, dimension)
                    selected = ranking[0]
                    exploration = memory.explore(world, selected)
                    reopened = exploration['reopened_second_sides']
                    identity_hits = sum(reopened[role] == getattr(selected['alignment'], role).sides()['side2']
                                        for role in ('left', 'right'))
                    expected = annotation['expected_memory'] is not None
                    rows.append({'dimensions': dimension, 'seed': seed, 'case': case, 'variant': variant,
                                 'expected_memory': annotation['expected_memory'],
                                 'top_memories': sorted({row['memory'] for row in top}),
                                 'all_top_compatible': all(compatible(row, annotation) for row in top) if expected else None,
                                 'expected_in_attention_band': any(compatible(row, annotation) for row in active) if expected else None,
                                 'top_count': len(top), 'active_count': len(active), 'top_score': selected['score'],
                                 'episode_sides_recovered': identity_hits, 'episode_sides_total': 2,
                                 'questions': len(exploration['questions']),
                                 'reported_decoding_errors': len(exploration['decoding_errors']),
                                 'certified_relations': len(exploration['certified_relations'])})
                    if dimension == max(dimensions) and seed == seeds[0] and variant == 0:
                        # One representative per active memory, not a secretly gold-selected binding.
                        alternatives = {}
                        for item in active:
                            if item['memory'] not in alternatives:
                                alternatives[item['memory']] = memory.explore(world, item)
                        examples[case] = {'workspace': asdict(world), 'evaluation_only': annotation,
                                          'top_ties': len(top), 'attention_band_count': len(active),
                                          'selection_is_representative_when_tied': len(top) > 1,
                                          'exploration': exploration, 'active_memory_explorations': alternatives}
        print(f'Completed {dimension} dimensions', flush=True)
    buckets = defaultdict(list)
    for row in rows:
        buckets[(row['dimensions'], row['case'])].append(row)
    summary = []
    for (dimension, case), trials in buckets.items():
        expected = trials[0]['expected_memory'] is not None
        summary.append({'dimensions': dimension, 'case': case, 'trials': len(trials),
                        'all_top_compatible_rate': mean(r['all_top_compatible'] for r in trials) if expected else None,
                        'expected_in_band_rate': mean(r['expected_in_attention_band'] for r in trials) if expected else None,
                        'mean_top_count': mean(r['top_count'] for r in trials),
                        'mean_active_count': mean(r['active_count'] for r in trials),
                        'episode_side_recovery_rate': sum(r['episode_sides_recovered'] for r in trials)/(2*len(trials)),
                        'mean_questions': mean(r['questions'] for r in trials),
                        'reported_decoding_errors': sum(r['reported_decoding_errors'] for r in trials),
                        'formal_certifications': sum(r['certified_relations'] for r in trials)})
    here = Path(__file__).parent
    source_paths = [here/name for name in ('memory.py', 'workspace.py', 'engine.py', 'scenes.py', 'benchmark.py')]
    source_paths.append(here.parent/'vector_composition/core.py')
    hashes = {str(path.relative_to(here.parent)).replace('\\', '/'): sha256(path.read_bytes()).hexdigest()
              for path in source_paths}
    return {'experiment': 'vector_blends_v0.5', 'dimensions': dimensions, 'seeds': seeds,
            'geometry_variants_per_case': variants, 'source_sha256': hashes,
            'generic_memory_sha256': memory_digest(VectorBlendMemory().spaces),
            'memory_is_explicitly_seeded': True, 'training': None, 'model_calls': 0,
            'scores_are_probabilities': False, 'attention_band': 'top_score - 2/sqrt(dimensions)',
            'attention_band_is_calibrated': False, 'symbolic_ranking_fallback': False,
            'summary': summary, 'generic_opening_trials': openings, 'bit_noise_trials': noise,
            'trials': rows, 'examples': examples}


def report(result: dict) -> str:
    dimension = max(result['dimensions'])
    lines = ['# Memoria vettoriale dei blend SAS — v0.5', '',
             f"{len(result['trials'])} prove: {len(CASES)} casi × {result['geometry_variants_per_case']} varianti geometriche × {len(result['seeds'])} seed × {len(result['dimensions'])} dimensioni.",
             'Memoria di Generic Spaces esplicita, senza addestramento o chiamate Jev. Ranking esclusivamente vettoriale.', '',
             f'## Attivazione e riapertura a {dimension} dimensioni', '',
             '| Caso | Primi compatibili con bersaglio | Bersaglio nella fascia di attenzione | Recupero segmenti delle istanze |',
             '|---|---:|---:|---:|']
    for row in result['summary']:
        if row['dimensions'] != dimension:
            continue
        first = f"{row['all_top_compatible_rate']:.1%}" if row['all_top_compatible_rate'] is not None else 'esplorativo'
        band = f"{row['expected_in_band_rate']:.1%}" if row['expected_in_band_rate'] is not None else 'esplorativo'
        lines.append(f"| {row['case']} | {first} | {band} | {row['episode_side_recovery_rate']:.1%} |")
    lines += ['', '## Apertura dei Generic Spaces memorizzati', '',
              '| Dimensioni | Recupero esatto dei figli dal vettore del genitore |', '|---:|---:|']
    for dimension in result['dimensions']:
        trials = [r for r in result['generic_opening_trials'] if r['dimensions'] == dimension]
        rate = sum(r['recovered'] for r in trials)/sum(r['total'] for r in trials)
        lines.append(f'| {dimension} | {rate:.1%} |')
    lines += ['', '## Perturbazione dei bit della memoria', '',
              'Questo è rumore di codifica, non rumore percettivo o dati geometrici mancanti.', '',
              '| Dimensioni | Bit invertiti | Richiamo esatto del blend | Recupero figli diretti |',
              '|---:|---:|---:|---:|']
    for dimension in result['dimensions']:
        for fraction in (0., .05, .15, .30):
            trials = [r for r in result['bit_noise_trials'] if r['dimensions'] == dimension and r['bit_flip_fraction'] == fraction]
            recall = mean(r['unique_memory_recovered'] for r in trials)
            opening = sum(r['children_recovered'] for r in trials)/sum(r['children_total'] for r in trials)
            lines.append(f'| {dimension} | {fraction:.0%} | {recall:.1%} | {opening:.1%} |')
    paragraphs = [
        'I primi candidati sono valutati come insieme: una parità fra due assegnazioni corrette non diventa un errore, né viene presentata come una selezione unica. La fascia conserva le attivazioni a distanza al più 2/sqrt(D) dal punteggio massimo; è una scelta euristica, non una probabilità o un intervallo di confidenza.',
        'Quando manca la relazione angolare, SAS e il controllo con angolo non compreso possono restare entrambi attivi. Una piccola differenza fra codifiche non prova che il sistema abbia risolto questa ambiguità. I risultati riportano sia il primo rango sia la fascia, senza eliminare il controllo concorrente.',
        'La memoria contiene SAS, SAS con lato comune e due controlli SSA, composti dagli stessi gruppi di segmenti, angoli e opposizioni. Questi Generic Spaces sono forniti esplicitamente; non sono appresi dall’esperimento. SSA non viene trattato come criterio generale di congruenza.',
        'Le chiusure triangolari, le assegnazioni di ruolo e le incidenze sono proposte da una grammatica esplicita. Le uguaglianze provengono dalle premesse o dall’identità di un oggetto, mai dalla lettura delle coordinate. I vettori selezionano blend e binding e ne guidano l’apertura; il grafo conserva riferimenti esatti e provenienza.',
        'Le domande suggerite attraverso le opposizioni restano ipotesi, anche quando incontrano una disuguaglianza nota nello scaleno. Non è integrato un certificatore. Il numero di certificazioni è zero per progetto e non misura un successo dimostrativo.',
        'Il caso con raggi fornisce già l’uguaglianza derivante dalla costruzione della circonferenza: prova una nuova istanziazione con quella provenienza, non l’apprendimento autonomo del concetto di raggio. Le varianti cambiano forma, nomi, orientamento e scala entro otto famiglie dichiarate; non sono altrettante proposizioni indipendenti.',
        'La riapertura usa memoria di cleanup dei componenti noti, con pulizia fra i livelli. Non è una ricostruzione senza memoria. Gli episodi riaprono segmenti concreti, distinguendo un oggetto condiviso da due oggetti di uguale misura.',
        'Questa versione dà priorità alla rappresentazione vettoriale. Non contiene un nuovo confronto prestazionale con un sistema simbolico e non dimostra che i vettori siano universalmente migliori per il blending.'
    ]
    lines += ['', '## Interpretazione e limiti', '']
    for paragraph in paragraphs:
        lines += [paragraph, '']
    lines += ['## Provenienza', '']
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
    print(json.dumps({'trials': len(result['trials']), 'output': str(args.output)}, indent=2))


if __name__ == '__main__':
    main()
