"""Controlled tasks. Geometry and evaluation labels stay outside the scorer."""
from __future__ import annotations

from dataclasses import replace
import json
from random import Random

from ..vector_blends.scenes import make_case
from ..vector_blends.workspace import World, angle, segment
from ..vector_composition.core import Workspace, Edge
from .consolidate import rank_new_episode, transferable_cue
from .explore import start


def episode(case, variant, distractors=0):
    # A disconnected competing construction has the same topology and distinct history.
    world, ann = make_case('bisector_complete' if case == 'kite' else case, variant)
    points, edges = dict(world.geometry.points), list(world.geometry.edges)
    if case == 'kite':
        # Move the second endpoint beyond the base. The two outer rays at D
        # now enclose a convex angle instead of a straight angle.
        n = ann['point_names']
        c, d = (points[n[k]] for k in ('C', 'D'))
        points[n['D']] = tuple(y + .65*(y-x) for x, y in zip(c, d))
    for index in range(distractors):
        other, _ = make_case('bisector_complete', variant+17+index)
        tags = {k: 'competing_' + k for k in other.geometry.points}
        for name, (x, y) in other.geometry.points.items():
            points[tags[name]] = (x+50*(index+1), y)
        edges.extend(Edge(tags[e.start], tags[e.end], f'{index}/{e.event}') for e in other.geometry.edges)
    # Blind identifiers across main and competing constructions.
    labels = [f'w{variant}_{i}' for i in range(len(points))]
    Random(50+variant).shuffle(labels)
    mapping = dict(zip(points, labels))
    geometry = Workspace(points, edges).transformed(rename=mapping)
    def rename(encoded):
        typ, *names = json.loads(encoded)
        parts = [mapping[k] for k in names]
        return segment(*parts) if typ == 'segment' else angle(parts[1], parts[0], parts[2])
    evidence = [replace(e, left=rename(e.left), right=rename(e.right)) for e in world.evidence]
    return World(geometry, evidence), {k: mapping[v] for k, v in ann['point_names'].items()}


def transfer(model, experience, variant, condition):
    # Distinct candidate episodes, each with its own local angular focus.
    # This is retrieval among cases, not a single crowded construction.
    target = 'bisector_complete' if condition == 'complete' else 'bisector_side_hidden'
    other = 'bisector_side_hidden' if condition == 'ambiguous' else 'scalene_bisector'
    cases = [target, other, 'scalene_bisector']
    options, decoded, names = [], {}, []
    for i, case in enumerate(cases):
        world, _ = episode(case, 1000+3*variant+i)
        if condition == 'ambiguous' and i == 1:
            world, _ = episode('scalene_bisector', 1000+3*variant+i)
            world = World(world.geometry, [e for e in world.evidence if e.relation != 'unequal'])
        _, focus, _, _, memory, _ = start(world, model)
        assert memory.context != experience['source_context']
        names.append(focus.arm)
        options.append((focus.arm, transferable_cue(memory, focus.arm)))
        decoded[focus.arm] = transferable_cue(memory, focus.arm, True)
    Random(variant).shuffle(options)
    results = {}
    for mode in ('vector', 'vector_flat', 'vector_signed', 'vector_evidence', 'symbolic', 'given_support', 'frozen'):
        cues = [(k, decoded[k]) for k, _ in options] if mode.startswith('vector') else options
        rows = rank_new_episode(model.encoder, experience, cues, mode)
        best = [r['candidate'] for r in rows if r['score'] == rows[0]['score']]
        results[mode] = {'only_target': best == [names[0]], 'includes_target': names[0] in best,
                         'top_count': len(best), 'ranking': rows}
    return {'condition': condition, 'input_roles': dict(options), 'decoded_roles': decoded,
            'evaluation_target': names[0],
            'results': results}
