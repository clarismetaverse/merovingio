"""Context-scoped, reversible element memory. The event ledger is the source of truth."""
from __future__ import annotations

from dataclasses import asdict, dataclass
from hashlib import sha256
import json

from ..vector_blends.memory import BlendVectors


def digest(value) -> str:
    return sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


@dataclass(frozen=True, order=True)
class Membership:
    element: str
    group: str
    role: str
    status: str
    source: str


class ElementMemory:
    """Identity is immutable. New relations are separate, role-bound contributions."""

    def __init__(self, encoder: BlendVectors, context: str):
        self.encoder = encoder
        self.vsa = encoder.vsa
        self.context = context
        self.frozen = False
        self.records: set[Membership] = set()
        self.groups: dict[str, dict] = {}
        self._active: dict[str, int] = {}

    def identity(self, element: str) -> int:
        return self.vsa.atom('object:' + digest([self.context, element]))

    def probe(self, group: str, role: str) -> int:
        return self.vsa.bind(self.vsa.atom('membership:' + digest([self.context, group])),
                             self.vsa.atom('role:' + role))

    def components(self, element: str) -> list[int]:
        items = [self.identity(element)]
        for m in sorted(self.records):
            if m.element == element:
                key = self.probe(m.group, m.role)
                items.extend([key, self.vsa.bind(key, self.vsa.atom('support:' + digest([m.status, m.source])))])
        return items

    def vector(self, element: str) -> int:
        if self.frozen:
            return self.identity(element)
        if element not in self._active:
            self._active[element] = self.vsa.bundle(self.components(element))
        return self._active[element]

    def record(self, group: str, structure: dict, bindings: list[tuple[str, str]],
               status: str, source: str) -> None:
        if status not in ('observed', 'hypothesis', 'externally_verified'):
            raise ValueError('unknown epistemic status')
        if not source or not bindings:
            raise ValueError('a source and at least one role are required')
        if group in self.groups and self.groups[group] != structure:
            raise ValueError('group id collision')
        self.groups[group] = json.loads(json.dumps(structure))
        for role, element in bindings:
            self.records.add(Membership(element, group, role, status, source))
            self._active.pop(element, None)

    def rollback_hypotheses(self) -> None:
        self.records = {m for m in self.records if m.status != 'hypothesis'}
        active = {m.group for m in self.records}
        self.groups = {k: v for k, v in self.groups.items() if k in active}
        self._active.clear()

    def recall(self, element: str) -> list[dict]:
        # All stored group-role addresses compete. No reverse-index lookup by element.
        keys = {(m.group, m.role) for m in self.records}
        scores = [{'group': g, 'role': r,
                   'score': self.vsa.similarity(self.vector(element), self.probe(g, r))}
                  for g, r in sorted(keys)]
        return sorted(scores, key=lambda x: -x['score'])

    def snapshot(self) -> dict:
        return {'context': self.context, 'seed': self.vsa.seed, 'dimensions': self.vsa.dimensions,
                'frozen': self.frozen,
                'groups': self.groups.copy(), 'records': [asdict(m) for m in sorted(self.records)]}

    @classmethod
    def load(cls, data: dict) -> ElementMemory:
        memory = cls(BlendVectors(data['dimensions'], data['seed']), data['context'])
        memory.frozen = data['frozen']
        for m in data['records']:
            memory.record(m['group'], data['groups'][m['group']], [(m['role'], m['element'])],
                          m['status'], m['source'])
        return memory
