"""Perceptual role proposals and declared evidence; no metric theorem search."""

from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations, permutations, product
import json

from NMerovingio.experiments.vector_composition.core import Workspace
from .memory import Packet, angle_pair, compose, packet, segment_pair


def segment(a: str, b: str) -> str:
    return json.dumps(['segment', *sorted((a, b))], separators=(',', ':'))


def angle(a: str, center: str, b: str) -> str:
    return json.dumps(['angle', center, *sorted((a, b))], separators=(',', ':'))


@dataclass(frozen=True)
class Evidence:
    left: str
    right: str
    relation: str
    provenance: str


@dataclass
class World:
    geometry: Workspace
    evidence: list[Evidence]

    def measure(self, left: str, right: str) -> str | None:
        if left == right:
            return 'equal'
        values = {e.relation for e in self.evidence if {e.left, e.right} == {left, right}}
        if len(values) > 1:
            raise ValueError('conflicting evidence')
        return next(iter(values), None)


@dataclass(frozen=True)
class TriangleView:
    center: str
    first: str
    second: str

    @property
    def vertices(self) -> frozenset[str]:
        return frozenset((self.center, self.first, self.second))

    def sides(self) -> dict[str, str]:
        return {'side1': segment(self.center, self.first),
                'side2': segment(self.center, self.second),
                'closing': segment(self.first, self.second)}

    def angles(self) -> dict[str, str]:
        return {'included': angle(self.first, self.center, self.second),
                'first_tip': angle(self.center, self.first, self.second),
                'second_tip': angle(self.center, self.second, self.first)}

    def instance(self) -> Packet:
        return packet('triangle_instance', segments=packet('segment_bindings', **self.sides()),
                      angles=packet('angle_bindings', **self.angles()),
                      vertices=packet('vertex_bindings', center=self.center,
                                      first=self.first, second=self.second))


@dataclass(frozen=True)
class Alignment:
    left: TriangleView
    right: TriangleView
    left_site: str
    right_site: str

    def cue(self, world: World) -> Packet:
        left, right = self.left.sides(), self.right.sides()
        sides = segment_pair(world.measure(left['side1'], right['side1']),
                             world.measure(left['side2'], right['side2']))
        angles = angle_pair(self.left_site, self.right_site,
                            world.measure(self.left.angles()[self.left_site], self.right.angles()[self.right_site]))
        aliases = {f'left.{lr}=right.{rr}': 'same_object'
                   for lr in ('side1', 'side2') for rr in ('side1', 'side2') if left[lr] == right[rr]}
        return compose(sides, angles, packet('identity_links', **aliases) if aliases else None)


def triangle_views(world: World) -> list[TriangleView]:
    """All role assignments of nondegenerate, three-edge cycles.

    Closure/ordering is a declared perceptual grammar. It never tests equal lengths
    or angle measures, and does not infer a missing edge across subdivided edges.
    """
    world.geometry.validate()
    edges = {frozenset((edge.start, edge.end)) for edge in world.geometry.edges}
    result = []
    for vertices in combinations(sorted(world.geometry.points), 3):
        if not all(frozenset(pair) in edges for pair in combinations(vertices, 2)):
            continue
        a, b, c = [world.geometry.points[name] for name in vertices]
        cross = (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
        scale = max((b[0]-a[0])**2+(b[1]-a[1])**2,
                    (c[0]-a[0])**2+(c[1]-a[1])**2)
        if abs(cross) <= 1e-10*scale:
            continue
        result.extend(TriangleView(*assignment) for assignment in permutations(vertices))
    return result


def alignments(world: World) -> list[Alignment]:
    views = triangle_views(world)
    grouped = {}
    for view in views:
        grouped.setdefault(view.vertices, []).append(view)
    result = []
    for lefts, rights in combinations(grouped.values(), 2):
        for left, right in product(lefts, rights):
            for ls, rs in product(('included', 'first_tip', 'second_tip'), repeat=2):
                result.append(Alignment(left, right, ls, rs))
    return result
