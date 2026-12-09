"""Small construction families with evidence supplied separately from coordinates."""

from __future__ import annotations

import json
from math import hypot
from random import Random

from NMerovingio.experiments.vector_composition.core import Edge, Workspace
from .workspace import Evidence, World, angle, segment


CASES = ('bisector_complete', 'bisector_angle_hidden', 'bisector_side_hidden',
         'distinct_equal_sides', 'nonincluded_angle', 'median_transfer',
         'circle_radius_transfer', 'scalene_bisector')


def make_case(case: str, variant: int = 0) -> tuple[World, dict]:
    if case not in CASES:
        raise ValueError('unknown case')
    width = 1.2 + (variant % 7)*.23
    height = 2.1 + (variant % 5)*.37
    cx = .37*width if case == 'scalene_bisector' else 0.
    left_length, right_length = hypot(cx+width, height), hypot(cx-width, height)
    vx = (-width-cx)/left_length+(width-cx)/right_length
    vy = -height/left_length-height/right_length
    dx = cx-height/vy*vx
    points = {'A': (-width, 0.), 'B': (width, 0.), 'C': (cx, height), 'D': (dx, 0.)}
    edges = [Edge('A', 'C', 'triangle'), Edge('B', 'C', 'triangle'),
             Edge('A', 'D', 'base'), Edge('D', 'B', 'base'), Edge('C', 'D', 'partition')]
    evidence = []
    center_targets = {'C'}
    expected_memory = 'SAS_shared_side'
    if case in ('distinct_equal_sides', 'nonincluded_angle'):
        # Two disjoint triangles. Equal second sides must not become one object.
        points = {'A': (-width, 0.), 'C': (0., height), 'D': (0., 0.),
                  'E': (5*width, 0.), 'H': (6*width, height), 'F': (6*width, 0.)}
        edges = [Edge(a, b, event) for a, b, event in
                 [('A', 'C', 'first'), ('C', 'D', 'first'), ('D', 'A', 'first'),
                  ('E', 'H', 'second'), ('H', 'F', 'second'), ('F', 'E', 'second')]]
        evidence = [Evidence(segment('A', 'C'), segment('E', 'H'), 'equal', 'given'),
                    Evidence(segment('C', 'D'), segment('H', 'F'), 'equal', 'given')]
        if case == 'nonincluded_angle':
            evidence.append(Evidence(angle('C', 'A', 'D'), angle('H', 'E', 'F'), 'equal', 'given'))
            expected_memory = 'SSA_nonincluded_control'
        else:
            evidence.append(Evidence(angle('A', 'C', 'D'), angle('E', 'H', 'F'), 'equal', 'given'))
            expected_memory = 'SAS'
        center_targets = {'C', 'H'}
    else:
        if case != 'bisector_side_hidden':
            provenance = 'equal_radii_of_same_circle' if case == 'circle_radius_transfer' else 'given_isosceles'
            evidence.append(Evidence(segment('A', 'C'), segment('B', 'C'),
                                     'unequal' if case == 'scalene_bisector' else 'equal', provenance))
        if case in ('bisector_complete', 'bisector_side_hidden', 'scalene_bisector'):
            evidence.append(Evidence(angle('A', 'C', 'D'), angle('B', 'C', 'D'), 'equal', 'angle_bisection'))
        if case in ('median_transfer', 'circle_radius_transfer'):
            evidence.append(Evidence(segment('A', 'D'), segment('D', 'B'), 'equal', 'midpoint_construction'))
            center_targets = {'C', 'D'}
    names = list(points)
    shuffled = list(range(len(names)))
    Random(200+variant).shuffle(shuffled)
    rename = {old: f'p{variant}_{shuffled[i]}' for i, old in enumerate(names)}
    geometry = Workspace(points, edges).transformed(angle=variant*.71, reflect=bool(variant % 2),
                                                    scale=.7+(variant % 3)*.6, rename=rename)

    def renamed(obj: str) -> str:
        values = json.loads(obj)
        if values[0] == 'segment':
            return segment(rename[values[1]], rename[values[2]])
        return angle(rename[values[2]], rename[values[1]], rename[values[3]])

    evidence = [Evidence(renamed(e.left), renamed(e.right), e.relation, e.provenance) for e in evidence]
    # Evaluation-only labels: neither memory nor candidate ranking receives them.
    annotations = {'case': case, 'variant': variant, 'point_names': rename,
                   'expected_memory': expected_memory if case != 'scalene_bisector' else None,
                   'acceptable_centers': sorted(rename[p] for p in center_targets),
                   'coordinates_used_for_metric_equality': False}
    return World(geometry, evidence), annotations
