"""Paired, exhaustive mask experiment. Keep thresholds independent of lessons."""
from __future__ import annotations

import argparse
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
from statistics import mean

from ..generative_memory.memory import digest
from .attention import (Attention, Matcher, NAMES, THRESHOLD, EPISODE_GAIN,
                        NEIGHBOR_GAIN, ROUNDS, activate)
from .protocol import FEATURES, STAGES, LESSONS, contract

MODES = ('learned', 'frozen', 'shuffled', 'no_recurrence', 'uniform')
CUTOFFS = (.60, THRESHOLD, .80)
CONTROL = {'scalene_bisector': ('side_match', ('SAS', 'opposition', 'base_partition', 'perpendicular')),
           'kite': ('straight', ('base_partition', 'perpendicular'))}


def profile(values, sizes, cutoff):
    counts = [0]*(len(FEATURES)+1)
    totals = [0]*(len(FEATURES)+1)
    for v, k in zip(values, sizes, strict=True):
        counts[k] += v >= cutoff
        totals[k] += 1
    curve = [h/n if n else None for h, n in zip(counts, totals)]
    first = next((k for k, n in enumerate(counts) if n), None)
    # Require sustained majority, so an isolated non-monotone crossing is not enough.
    k50 = next((k for k in range(len(curve)) if all(x is not None and x >= .5 for x in curve[k:])), None)
    return {'min_k': first, 'k50': k50, 'activation_curve': curve,
            'area': mean(x for x in curve if x is not None)}


def schedules(matcher, mode):
    model = Attention(matcher, mode)
    states = []
    for group in LESSONS:
        for lesson in group:
            model.observe(lesson)
        states.append((model.compiled(), digest(model.snapshot())))
    return states


def mask_scores(matcher, data, schedule, scene, indices):
    # Precompute the signed role products once for all memory stages.
    cues = data['scenes'][scene]['cues']
    patterns = set(p for seq in schedule.values() for state, _ in seq for p in state[0])
    rows = []
    for i in indices:
        sample = {k: cues[k] for k in data['masks'][i] if k in cues}
        rows.append({pat: matcher.project(sample, pat) for pat in patterns})
    return rows


def probe(matcher, data):
    """Individual events on an unchanged, deliberately incomplete view."""
    model = Attention(matcher)
    fields = ('arms', 'side_match', 'connector', 'straight', 'foot_sectors')
    visible = {k: data['scenes']['bisector_complete']['cues'][k] for k in fields}
    records = []
    for stage, group in zip(STAGES, LESSONS, strict=True):
        for lesson in group:
            model.observe(lesson)
        records.append({'stage': stage, 'observed': visible, 'memory': model.snapshot(),
                        'response': model.read(visible, trace=True),
                        'without_foot_sectors': model.read(
                            {k: v for k, v in visible.items() if k != 'foot_sectors'}, trace=True),
                        'converse_probe': model.read({'base_angles_match': 1, 'arms': 1,
                                                      'base_edge': 1}, trace=True)})
    return records


def reverse_probe(matcher):
    """Secondary test. Query I.6's own antecedent and a paired version missing the mark."""
    model = Attention(matcher)
    rows = []
    for group in LESSONS:
        for lesson in group:
            model.observe(lesson)
        cue = {'arms': 1, 'base_edge': 1}
        j = NAMES.index('opposition')
        rows.append({'with_mark': model.read({**cue, 'base_angles_match': 1})[j],
                     'without_mark': model.read(cue)[j]})
    return rows


def measure(data, matcher, identifier, dimensions, seed):
    plan = {mode: schedules(matcher, mode) for mode in MODES}
    sizes = [len(mask) for mask in data['masks']]
    positive = mask_scores(matcher, data, plan, 'bisector_complete', range(len(sizes)))
    # Paired foils differ only in the sign of one descriptor, and we score
    # selectivity only where that descriptor was actually visible.
    negatives = {}
    for scene, (cue, names) in CONTROL.items():
        indices = [i for i, mask in enumerate(data['masks']) if cue in mask]
        negatives[scene] = (indices, mask_scores(matcher, data, plan, scene, indices), names)
    results, foil_results, masks, timing = [], [], {}, []
    for mode, sequence in plan.items():
        cache = {}
        previous = None
        for stage, (state, memory_id) in zip(STAGES, sequence, strict=True):
            if state not in cache:
                cache[state] = [activate(row, state) for row in positive]
            rows = cache[state]
            tag = {'engine': identifier, 'dimensions': dimensions, 'seed': seed,
                   'mode': mode, 'stage': stage, 'memory_sha256': memory_id}
            if previous is not None:
                # This contrast was added after the initial pilot. The grouping
                # refers to the original curriculum, even for rotated labels.
                named = {k for lesson in LESSONS[STAGES.index(stage)] for k in lesson.openings}
                change = {name: mean(new[j]-old[j] for new, old in zip(rows, previous))
                          for j,name in enumerate(NAMES)}
                related = mean(change[k] for k in NAMES if k in named)
                other = mean(change[k] for k in NAMES if k not in named)
                timing.append({**tag, 'associated': related, 'other': other,
                               'contrast': related-other, 'changes': change})
            previous = rows
            if stage == STAGES[-1] and mode == 'learned':
                masks = {name: [int(row[j] >= THRESHOLD) for row in rows] for j, name in enumerate(NAMES)}
            for j, name in enumerate(NAMES):
                scores = [row[j] for row in rows]
                for cutoff in CUTOFFS if mode == 'learned' else (THRESHOLD,):
                    results.append({**tag, 'space': name, 'cutoff': cutoff,
                                    **profile(scores, sizes, cutoff)})
            if stage not in (STAGES[0], STAGES[-1]) or mode not in ('learned','shuffled','uniform'):
                continue
            for scene, (indices, observations, names) in negatives.items():
                foils = [activate(row, state) for row in observations]
                for name in names:
                    j = NAMES.index(name)
                    hits = mean(rows[i][j] >= THRESHOLD for i in indices)
                    wrong = mean(x[j] >= THRESHOLD for x in foils)
                    foil_results.append({**tag, 'space': name, 'scene': scene,
                                         'masks': len(indices), 'compatible': hits,
                                         'contradicted': wrong, 'separation': hits-wrong})
    return results, foil_results, masks, timing


def summarize(rows, keys, values):
    groups = defaultdict(list)
    for row in rows:
        groups[tuple(row[k] for k in keys)].append(row)
    result = []
    for key, items in groups.items():
        row = dict(zip(keys, key))
        row['replicates'] = len(items)
        for field in values:
            vals = [r[field] for r in items if r[field] is not None]
            row[field] = mean(vals) if vals else None
            if len(vals) < len(items):
                row[field+'_unreached'] = len(items)-len(vals)
        result.append(row)
    return result


def run(dimensions=(512,2048,8192), seeds=16):
    if seeds < 1:
        raise ValueError('positive number of seeds required')
    data = contract()
    before = digest(data)
    scores, control, comparisons, example = [], [], [], {}
    reference = Matcher(symbolic=True)
    s, c, exact, timing = measure(data, reference, 'symbolic', None, None)
    scores.extend(s)
    control.extend(c)
    example['symbolic'] = probe(reference, data)
    reverse = [{'engine':'symbolic', 'dimensions':None, 'seed':None, 'scores':reverse_probe(reference)}]
    for dim in dimensions:
        for seed in range(seeds):
            vector = Matcher(dim, seed)
            reverse.append({'engine':'vector', 'dimensions':dim, 'seed':seed, 'scores':reverse_probe(vector)})
            s, c, selected, contrast = measure(data, vector, 'vector', dim, seed)
            timing.extend(contrast)
            scores.extend(s)
            control.extend(c)
            for name in NAMES:
                a, b = selected[name], exact[name]
                comparisons.append({'dimensions': dim, 'seed': seed, 'space': name,
                                    'agreement': mean(x == y for x, y in zip(a, b)),
                                    'vector_only': sum(x > y for x, y in zip(a, b)),
                                    'symbolic_only': sum(x < y for x, y in zip(a, b))})
            if dim == max(dimensions) and seed == 0:
                example['vector'] = probe(vector, data)
        print(f'Completed {dim} dimensions', flush=True)
    assert digest(data) == before
    for r in scores:
        assert r['activation_curve'][0] == 0
    base = Path(__file__).parent
    paths = [base/name for name in ('attention.py', 'protocol.py', 'benchmark.py', 'report.py', 'viewer.html')]
    paths += [base.parent/name for name in ('generative_memory/explore.py','generative_memory/memory.py',
              'generative_memory/scenes.py','vector_blends/scenes.py','vector_blends/workspace.py',
              'vector_composition/core.py')]
    result = {'experiment': 'Panoptikon v0.8', 'contract_sha256': before, 'dimensions': list(dimensions),
              'seeds': list(range(seeds)), 'goal': None, 'cutoff': THRESHOLD, 'cutoffs': CUTOFFS,
              'episode_gain': EPISODE_GAIN, 'neighbor_gain': NEIGHBOR_GAIN, 'rounds': ROUNDS,
              'source_hashes': {p.relative_to(base.parent).as_posix(): sha256(p.read_bytes()).hexdigest()
                                for p in paths},
              'summary': summarize(scores, ['engine','dimensions','mode','stage','space','cutoff'],
                                   ['k50','min_k','area']),
              'controls': summarize(control, ['engine','dimensions','mode','stage','space','scene'],
                                    ['compatible','contradicted','separation']),
              'agreement': summarize(comparisons, ['dimensions','space'], ['agreement','vector_only','symbolic_only']),
              'specificity': summarize(timing, ['engine','dimensions','mode','stage'],
                                        ['associated','other','contrast']),
              'reverse_probe': reverse, 'timing': timing, 'profiles': scores, 'foil_profiles': control, 'paired': comparisons}
    return data, result, example


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dimensions', nargs='+', type=int, default=[512, 2048, 8192])
    parser.add_argument('--seeds', type=int, default=16)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    from .report import render, viewer
    data, result, example = run(args.dimensions, args.seeds)
    args.output.mkdir(parents=True, exist_ok=True)
    for name, value in [('contract',data),('results',result),('trace',example)]:
        (args.output/f'{name}.json').write_text(json.dumps(value, ensure_ascii=False,
            indent=None if name == 'results' else 2)+'\n', encoding='utf-8', newline='\n')
    (args.output/'REPORT.md').write_text(render(result, example), encoding='utf-8', newline='\n')
    (args.output/'explore.html').write_text(viewer(data, result), encoding='utf-8', newline='\n')


if __name__ == '__main__':
    main()
