"""One interface for goal-free vector recall and its exact symbolic reference."""
from __future__ import annotations

from collections import defaultdict

from ..vector_composition.core import BinaryVSA
from .protocol import PRIOR, Lesson

NAMES = tuple(PRIOR)
THRESHOLD = .70
EPISODE_GAIN = .50
NEIGHBOR_GAIN = .35
ROUNDS = 4


def clip(value):
    return min(1., max(0., value))


class Matcher:
    """Projection of a signed sum of role vectors on a memory, per memory role.

    Compute scalar products of bipolar sums by distributivity. In the exact
    control the Gram matrix is the identity. No random tie breaking is needed.
    """

    def __init__(self, dimensions=8192, seed=0, symbolic=False):
        self.vsa = BinaryVSA(dimensions, seed)
        self.symbolic = symbolic
        self._gram = {}
        self._coefficients = {}

    def atom(self, role):
        return self.vsa.bind(self.vsa.atom('role:' + role), self.vsa.atom('value:present'))

    def gram(self, left, right):
        if self.symbolic:
            return float(left == right)
        if (left, right) not in self._gram:
            self._gram[left, right] = self.vsa.similarity(self.atom(left), self.atom(right))
        return self._gram[left, right]

    def project(self, visible, prototype):
        total = 0.
        for key, sign in visible.items():
            address = key, prototype
            if address not in self._coefficients:
                self._coefficients[address] = sum(self.gram(key, role) for role in prototype)/len(prototype)
            total += sign*self._coefficients[address]
        return clip(total)


class Attention:
    """Teaching modifies episode links and co-activation counts, never the cutoff."""

    def __init__(self, matcher, mode='learned'):
        if mode not in ('learned', 'frozen', 'shuffled', 'no_recurrence', 'uniform'):
            raise ValueError('unknown memory control')
        self.matcher = matcher
        self.mode = mode
        self.episodes = defaultdict(list)
        self.links = defaultdict(lambda: defaultdict(int))
        self.seen = set()

    def observe(self, lesson: Lesson):
        if self.mode == 'frozen' or lesson.proposition in self.seen:
            return
        if not lesson.observations or not set(lesson.openings) <= set(NAMES):
            raise ValueError('invalid annotated episode')
        self.seen.add(lesson.proposition)
        names = lesson.openings
        if self.mode == 'shuffled':
            names = tuple(NAMES[(NAMES.index(key)+2) % len(NAMES)] for key in names)
        if self.mode == 'uniform':
            names = NAMES
        for key in names:
            self.episodes[key].append(lesson.observations)
            for other in names:
                if key != other:
                    self.links[key][other] += 1

    def snapshot(self):
        return {'episodes': {k: list(v) for k, v in self.episodes.items()},
                'links': {k: dict(v) for k, v in self.links.items()}, 'seen': sorted(self.seen)}

    def compiled(self):
        return compile_state(self.snapshot(), self.mode == 'no_recurrence')

    def read(self, visible, trace=False):
        if any(sign not in (-1, 1) for sign in visible.values()):
            raise ValueError('unknown cues must be omitted')
        state = self.compiled()
        projections = {pattern: self.matcher.project(visible, pattern) for pattern in state[0]}
        return activate(projections, state, trace)


def compile_state(snapshot, no_recurrence=False):
    episodes = tuple(tuple(snapshot['episodes'].get(name, ())) for name in NAMES)
    row_weights = []
    for name in NAMES:
        links = snapshot['links'].get(name, {})
        total = sum(links.values())
        row_weights.append(tuple((NAMES.index(other), weight/total)
                                 for other, weight in sorted(links.items()) if not no_recurrence))
    patterns = set(PRIOR.values()).union(p for cues in episodes for p in cues)
    return (tuple(sorted(patterns)), episodes, tuple(row_weights))


def activate(projections, state, trace=False):
    _, episodes, weights = state
    base = tuple(projections[p] for p in PRIOR.values())
    retrieval = tuple(sum(projections[p] for p in bank)/len(bank) if bank else 0. for bank in episodes)
    drive = tuple(b+(1-b)*EPISODE_GAIN*e for b, e in zip(base, retrieval))
    current = drive
    if trace:
        trajectory = [dict(zip(NAMES, current))]
    for _ in range(ROUNDS):
        # Synchronous recurrence. An isolated group retains its direct drive.
        current = tuple(d+(1-d)*NEIGHBOR_GAIN*sum(w*current[j] for j, w in neighbors)
                        if neighbors else d for d, neighbors in zip(drive, weights))
        if trace:
            trajectory.append(dict(zip(NAMES, current)))
    if trace:
        return {'direct': dict(zip(NAMES, base)), 'episodic': dict(zip(NAMES, retrieval)),
                'rounds': trajectory, 'questions': [name for name, a in zip(NAMES, current) if a >= THRESHOLD]}
    return current
