"""Local grouping, binary role binding and inspectable on-the-fly alignment.

No learned embeddings, theorem search, Jev calls or stored Generic Space templates.
Only the Python standard library is needed.
"""

from __future__ import annotations

from dataclasses import dataclass
from hashlib import shake_256
from itertools import combinations
import json
from math import atan2, cos, isfinite, pi, sin
from typing import Iterable


class BinaryVSA:
    """Binary spatter codes: XOR binding, majority superposition, Hamming similarity.

    Cleanup memory contains primitive fillers or explicitly supplied child vectors.
    It never contains an example of a complete source/target analogy.
    """

    def __init__(self, dimensions: int = 4096, seed: int = 0):
        if dimensions < 8 or dimensions % 8:
            raise ValueError('dimensions must be a positive multiple of 8, at least 8')
        self.dimensions = dimensions
        self.seed = seed
        self.mask = (1 << dimensions) - 1
        self.cache: dict[str, int] = {}

    def atom(self, name: str) -> int:
        if name not in self.cache:
            data = f'{self.seed}:{name}'.encode('utf-8')
            self.cache[name] = int.from_bytes(shake_256(data).digest(self.dimensions // 8), 'little')
        return self.cache[name]

    @staticmethod
    def bind(role: int, filler: int) -> int:
        return role ^ filler

    def bundle(self, vectors: Iterable[int]) -> int:
        vectors = tuple(vectors)
        if not vectors:
            raise ValueError('cannot bundle an empty collection')
        # Bit-sliced counters avoid a dependency on numerical libraries.
        planes: list[int] = []
        for vector in vectors:
            carry, index = vector, 0
            while carry:
                if index == len(planes):
                    planes.append(carry)
                    break
                carry, planes[index] = carry & planes[index], carry ^ planes[index]
                index += 1
        threshold = len(vectors) // 2
        greater, equal = 0, self.mask
        for index in reversed(range(max(len(planes), threshold.bit_length()))):
            plane = planes[index] if index < len(planes) else 0
            if (threshold >> index) & 1:
                equal &= plane
            else:
                greater |= equal & plane
                equal &= self.mask ^ plane
        if len(vectors) % 2 == 0:
            greater |= equal & self.atom('majority_tie_break')
        return greater

    def similarity(self, left: int, right: int) -> float:
        return 1.0 - 2.0 * (left ^ right).bit_count() / self.dimensions

    def encode(self, features: dict[str, str], bind_roles: bool = True) -> int:
        values = []
        for role, filler in features.items():
            value = self.atom('value:' + filler)
            values.append(self.bind(self.atom('role:' + role), value) if bind_roles else value)
        return self.bundle(values)

    def open_role(self, vector: int, role: str, vocabulary: Iterable[str]) -> list[dict]:
        probe = self.bind(vector, self.atom('role:' + role))
        result = [{'filler': value, 'similarity': self.similarity(probe, self.atom('value:' + value))}
                  for value in sorted(set(vocabulary))]
        return sorted(result, key=lambda row: -row['similarity'])


@dataclass(frozen=True)
class Edge:
    start: str
    end: str
    event: str


@dataclass
class Workspace:
    points: dict[str, tuple[float, float]]
    edges: list[Edge]

    def validate(self) -> None:
        if any(not isfinite(value) for point in self.points.values() for value in point):
            raise ValueError('coordinates must be finite')
        seen = set()
        for edge in self.edges:
            if edge.start not in self.points or edge.end not in self.points:
                raise ValueError('edge references an absent point')
            pair = frozenset((edge.start, edge.end))
            if len(pair) != 2 or pair in seen:
                raise ValueError('duplicate or self edge')
            seen.add(pair)
            if self.points[edge.start] == self.points[edge.end]:
                raise ValueError('zero-length edge')

    def transformed(self, angle: float = 0, reflect: bool = False,
                    scale: float = 1, rename: dict[str, str] | None = None) -> Workspace:
        rename = rename or {}
        if scale <= 0:
            raise ValueError('scale must be positive')
        c, s = cos(angle), sin(angle)
        points = {}
        for name, (x, y) in self.points.items():
            x = -x if reflect else x
            points[rename.get(name, name)] = (scale * (c*x-s*y) + 10, scale * (s*x+c*y) - 7)
        edges = [Edge(rename.get(e.start, e.start), rename.get(e.end, e.end), e.event) for e in self.edges]
        return Workspace(points, edges)


@dataclass
class Group:
    id: str
    center: str
    boundaries: tuple[str, str]
    interior: tuple[str, ...]
    parts: tuple[tuple[str, str, str], ...]
    generator_events: tuple[str, ...]
    features: dict[str, str]

    def references(self) -> dict:
        return {
            'whole': [self.boundaries[0], self.center, self.boundaries[1]],
            'center': self.center,
            'boundary': [[self.center, point] for point in self.boundaries],
            'partitioner': [[self.center, point] for point in self.interior],
            'parts': [list(part) for part in self.parts],
            'part_count': len(self.parts),
        }


def extract_groups(workspace: Workspace) -> list[Group]:
    """Enumerate non-reflex angular sectors and their local interior rays.

    This is a declared, engineered perceptual grammar, not learned grouping.
    It does not inspect lengths, angle equality, goals, point names or proof labels.
    """
    workspace.validate()
    adjacency: dict[str, list[tuple[str, str]]] = {name: [] for name in workspace.points}
    for edge in workspace.edges:
        adjacency[edge.start].append((edge.end, edge.event))
        adjacency[edge.end].append((edge.start, edge.event))
    groups = []
    eps = 1e-9
    for center, neighbors in adjacency.items():
        x, y = workspace.points[center]
        rays = sorted((atan2(workspace.points[p][1]-y, workspace.points[p][0]-x) % (2*pi), p, event)
                      for p, event in neighbors)
        for i, j in combinations(range(len(rays)), 2):
            for first, last in ((i, j), (j, i)):
                span = (rays[last][0] - rays[first][0]) % (2*pi)
                if span <= eps or span > pi + eps:
                    continue
                inside = sorted(((rays[k][0]-rays[first][0]) % (2*pi), rays[k][1], rays[k][2])
                                for k in range(len(rays)) if k not in (first, last)
                                and eps < (rays[k][0]-rays[first][0]) % (2*pi) < span-eps)
                a, b = rays[first][1], rays[last][1]
                inner = tuple(ray[1] for ray in inside)
                chain = (a,) + inner + (b,)
                parts = tuple((left, center, right) for left, right in zip(chain, chain[1:])) if inner else ()
                identifier = f'{center}|{a},{b}|{",".join(inner)}'
                groups.append(Group(identifier, center, (a, b), inner, parts,
                                    tuple(sorted({ray[2] for ray in inside})), {
                                        'whole': 'angle', 'boundary': 'ray_pair', 'center': 'point',
                                        'partitioner': 'ray' if len(inner) == 1 else ('ray_set' if inner else 'absent'),
                                        'parts': 'angular_sectors' if inner else 'absent',
                                        'part_count': str(len(parts)),
                                    }))
    return groups


def rank_groups(source: Group, candidates: list[Group], vsa: BinaryVSA,
                use_genealogy: bool = True, bind_roles: bool = True) -> list[dict]:
    query = vsa.encode(source.features, bind_roles)
    source_events = vsa.bundle(vsa.atom('event:' + event) for event in source.generator_events) if source.generator_events else None
    result = []
    for candidate in candidates:
        if candidate.id == source.id:
            continue
        structural = vsa.similarity(query, vsa.encode(candidate.features, bind_roles))
        context = 0.0
        if use_genealogy and source_events is not None and candidate.generator_events:
            candidate_events = vsa.bundle(vsa.atom('event:' + event) for event in candidate.generator_events)
            context = vsa.similarity(source_events, candidate_events)
        score = .8 * structural + .2 * context if use_genealogy else structural
        result.append({'group_id': candidate.id, 'center': candidate.center,
                       'structural_similarity': structural, 'genealogy_similarity': context,
                       'attention_score': score})
    # Equal scores remain ties; benchmark never counts list order as a success.
    return sorted(result, key=lambda row: -row['attention_score'])


def symbolic_rank(source: Group, candidates: list[Group]) -> list[dict]:
    """Exact feature-match baseline, using the same view and weights as the VSA."""
    result = []
    for candidate in candidates:
        if source.id == candidate.id:
            continue
        roles = set(source.features) | set(candidate.features)
        structure = sum(source.features.get(r) == candidate.features.get(r) for r in roles) / len(roles)
        events = set(source.generator_events) | set(candidate.generator_events)
        lineage = len(set(source.generator_events) & set(candidate.generator_events)) / len(events) if events else 0
        result.append({'group_id': candidate.id, 'attention_score': .8*structure+.2*lineage})
    return sorted(result, key=lambda row: -row['attention_score'])


def encode_instance(group: Group, vsa: BinaryVSA) -> int:
    """Keep physical fillers separate from the coarse structural retrieval view."""
    bindings = vsa.bundle(vsa.bind(vsa.atom('instance_role:' + role),
                                  vsa.atom('object:' + json.dumps(value, sort_keys=True)))
                          for role, value in group.references().items())
    return vsa.bundle([vsa.bind(vsa.atom('view:structure'), vsa.encode(group.features)),
                       vsa.bind(vsa.atom('view:instance'), bindings)])


def compose_alignment(source: Group, target: Group, vsa: BinaryVSA,
                      source_relations: list[dict] | None = None) -> dict:
    """Materialize shared roles after selection; no stored composite schema lookup."""
    source_vector, target_vector = encode_instance(source, vsa), encode_instance(target, vsa)
    combined = vsa.bundle([vsa.bind(vsa.atom('child:source'), source_vector),
                           vsa.bind(vsa.atom('child:target'), target_vector)])
    members = {'source': source_vector, 'target': target_vector}
    recovered = {}
    for role in members:
        probe = vsa.bind(combined, vsa.atom('child:' + role))
        scores = {name: vsa.similarity(probe, value) for name, value in members.items()}
        recovered[role] = scores
    shared = {role: value for role, value in source.features.items() if target.features.get(role) == value}
    questions = [{'predicate': relation['predicate'], 'target_role': relation['role'],
                  'target_members': target.references()[relation['role']],
                  'source_provenance': relation['provenance'], 'status': 'question_not_fact'}
                 for relation in (source_relations or []) if relation['role'] in shared]
    return {
        'status': 'proposed_alignment',
        'source_group': source.id, 'target_group': target.id,
        'shared_roles': shared,
        'role_maps': {role: {'source': source.references()[role], 'target': target.references()[role]}
                      for role in shared},
        'genealogy': {'source': list(source.generator_events), 'target': list(target.generator_events)},
        'new_question': 'Quale relazione tra le parti di una organizzazione merita di essere esplorata nell’altra?',
        'certified_relations': [],
        'projected_questions': questions,
        'composite_vector_hex': format(combined, 'x'),
        'child_recovery_similarities': recovered,
        'note': 'Structural retrieval and instance identity use distinct vector views; role_maps retain exact references.',
    }
