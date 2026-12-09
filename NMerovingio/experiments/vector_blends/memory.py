"""Hierarchical binary vectors: bind, superpose, retrieve and open Generic Spaces.

Generic Spaces are seeded relational memories, not complete proof trajectories.
Names of memories are metadata: they are never encoded in the retrieval vectors.
"""

from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
import json

from NMerovingio.experiments.vector_composition.core import BinaryVSA


@dataclass(frozen=True)
class Packet:
    kind: str
    slots: tuple[tuple[str, 'Packet | str'], ...]

    def fields(self) -> dict:
        return dict(self.slots)

    def data(self) -> dict:
        return {'kind': self.kind, 'slots': {
            role: value.data() if isinstance(value, Packet) else value
            for role, value in self.slots}}


def packet(kind: str, **slots: Packet | str) -> Packet:
    return Packet(kind, tuple(sorted(slots.items())))


class BlendVectors:
    """Role-bound, nested VSA; one cyclic permutation separates nesting levels.

    Opening uses a finite cleanup memory, with an explicit similarity and margin.
    The operation is approximate; exact provenance lives alongside the vectors.
    """

    def __init__(self, dimensions: int = 8192, seed: int = 0):
        self.vsa = BinaryVSA(dimensions, seed)
        self.shift = 17 % dimensions
        self.cache: dict[Packet | str, int] = {}
        self.bank: dict[Packet | str, int] = {}

    def permute(self, vector: int, inverse: bool = False) -> int:
        n = self.vsa.dimensions
        shift = (-self.shift if inverse else self.shift) % n
        return ((vector << shift) | (vector >> (n-shift))) & self.vsa.mask

    def vector(self, value: Packet | str) -> int:
        if value not in self.cache:
            if isinstance(value, str):
                result = self.vsa.atom('filler:' + value)
            else:
                fields = dict(value.slots)
                if '$kind' in fields:
                    raise ValueError('$kind is a reserved role')
                fields['$kind'] = value.kind
                result = self.vsa.bundle(
                    self.vsa.bind(self.vsa.atom('slot:' + role), self.permute(self.vector(child)))
                    for role, child in sorted(fields.items()))
            self.cache[value] = result
        return self.cache[value]

    def remember(self, value: Packet | str) -> None:
        if value in self.bank:
            return
        self.bank[value] = self.vector(value)
        if isinstance(value, Packet):
            self.remember(value.kind)
            for _, child in value.slots:
                self.remember(child)

    def open(self, vector: int, role: str) -> tuple[Packet | str, dict]:
        if not self.bank:
            raise ValueError('cleanup memory is empty')
        probe = self.permute(self.vsa.bind(vector, self.vsa.atom('slot:' + role)), inverse=True)
        scores = sorted(((self.vsa.similarity(probe, encoded), value)
                         for value, encoded in self.bank.items()), key=lambda item: -item[0])
        best, value = scores[0]
        return value, {'similarity': best,
                       'margin': best-scores[1][0] if len(scores) > 1 else None,
                       'ties': sum(abs(score-best) < 1e-12 for score, _ in scores),
                       'cleanup_candidates': len(scores)}

    def open_path(self, vector: int, path: tuple[str, ...]) -> tuple[Packet | str, list[dict]]:
        trace = []
        value: Packet | str = ''
        for role in path:
            value, score = self.open(vector, role)
            trace.append({'role': role, 'decoded': value.data() if isinstance(value, Packet) else value,
                          **score})
            # Cleanup between levels; do not pretend to invert a lossy bundle exactly.
            vector = self.vector(value)
        return value, trace


def segment_pair(first: str | None = None, second: str | None = None) -> Packet:
    def correspondence(role: str, relation: str | None) -> Packet:
        slots = {'left_role': role, 'right_role': role}
        if relation is not None:
            slots['measure'] = relation
        return packet('segment_correspondence', **slots)
    return packet('segment_space', first=correspondence('side1', first),
                  second=correspondence('side2', second))


def angle_pair(left_site: str, right_site: str, measure: str | None = None) -> Packet:
    slots = {'left_site': left_site, 'right_site': right_site}
    if measure is not None:
        slots['measure'] = measure
    return packet('angle_space', **slots)


def oppositions() -> Packet:
    return packet('opposition_space',
                  included=packet('angle_side', angle='included', side='closing'),
                  first_tip=packet('angle_side', angle='first_tip', side='side2'),
                  second_tip=packet('angle_side', angle='second_tip', side='side1'))


def compose(sides: Packet, angles: Packet, identity: Packet | None = None) -> Packet:
    slots = {'segments': sides, 'angles': angles, 'oppositions': oppositions()}
    if identity is not None:
        slots['identity'] = identity
    return packet('relational_blend', **slots)


def generic_spaces() -> dict[str, Packet]:
    """Explicit seed memory; primitive parts are shared by the composed memories.

    SSA is a comparison space, not a triangle-congruence theorem.
    """
    sides = segment_pair('equal', 'equal')
    common = packet('identity_links', **{'left.side2=right.side2': 'same_object'})
    sas = angle_pair('included', 'included', 'equal')
    ssa = angle_pair('first_tip', 'first_tip', 'equal')
    return {'SAS': compose(sides, sas),
            'SAS_shared_side': compose(sides, sas, common),
            'SSA_nonincluded_control': compose(sides, ssa),
            'SSA_shared_nonincluded_control': compose(sides, ssa, common)}


def memory_digest(memories: dict[str, Packet]) -> str:
    serialized = json.dumps({name: value.data() for name, value in memories.items()}, sort_keys=True)
    return sha256(serialized.encode()).hexdigest()
