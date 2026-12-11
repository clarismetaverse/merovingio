"""How often does the four-cue example's entire sequence repeat? Post-hoc diagnostic."""
from __future__ import annotations

from collections import Counter
import json
from pathlib import Path

from ..generative_memory.memory import digest
from .attention import Matcher, NAMES, THRESHOLD, activate
from .benchmark import mask_scores, schedules
from .protocol import contract


def matching_masks(data, matcher):
    schedule = schedules(matcher, 'learned')
    rows = mask_scores(matcher, data, {'learned': schedule}, 'bisector_complete', range(len(data['masks'])))
    first = {'SAS', 'opposition'}
    both = first | {'apex_partition', 'base_partition'}
    target = [set(), first, first, both, both | {'perpendicular'}]
    matches = set()
    for i, row in enumerate(rows):
        if all({name for name, score in zip(NAMES, activate(row, state)) if score >= THRESHOLD} == expected
               for (state, _), expected in zip(schedule, target, strict=True)):
            matches.add(i)
    return matches


def main():
    data = contract()
    result = json.loads((Path(__file__).parent/'results'/'results.json').read_text(encoding='utf-8'))
    assert digest(data) == result['contract_sha256']
    assert THRESHOLD == result['cutoff']
    dim = max(result['dimensions'])
    reference = matching_masks(data, Matcher(symbolic=True))
    vectors = [matching_masks(data, Matcher(dim, seed)) for seed in result['seeds']]
    common = reference.intersection(*vectors)
    print(f"Symbolic: {len(reference)} / {len(data['masks'])}")
    print(f"Vector {dim} (matches -> number of seeds): {dict(Counter(map(len, vectors)))}")
    print(f"Shared by all: {len(common)} / {len(data['masks'])}")
    for i in sorted(common):
        print('  ', ', '.join(data['masks'][i]))


if __name__ == '__main__':
    main()
