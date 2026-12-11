"""A local move opens an incident ray. Only executed moves can create new spaces."""
from __future__ import annotations

from dataclasses import asdict, dataclass
from itertools import combinations
import json
from random import Random

from ..vector_blends.engine import VectorBlendMemory
from ..vector_blends.memory import packet
from ..vector_blends.workspace import Alignment, TriangleView, World, angle, segment
from .memory import ElementMemory, digest


@dataclass(frozen=True, order=True)
class Move:
    center: str
    toward: str

    @property
    def arm(self):
        return segment(self.center, self.toward)


def neighborhood(world):
    world.geometry.validate()
    neighbors = {p: {} for p in world.geometry.points}
    for edge in world.geometry.edges:
        neighbors[edge.start][edge.end] = edge.event
        neighbors[edge.end][edge.start] = edge.event
    return neighbors


def moves(neighbors):
    # A probe is just one directed arm. No pair or straight angle is tested here.
    return sorted(Move(center, tip) for center, adjacent in neighbors.items()
                  if len(adjacent) >= 3 for tip in adjacent)


def open_arm(world: World, neighbors: dict, move: Move):
    """Assemble local wedges on opposite sides of an opened ray.

    Cyclic order and collinearity are perceptual primitives. No metric equality,
    division of a base, or right angle is read from coordinates.
    """
    center, tip = move.center, move.toward
    adjacent = neighbors[center]
    if tip not in adjacent:
        raise ValueError('absent arm')
    x, y = world.geometry.points[center]

    def direction(p):
        u, v = world.geometry.points[p]
        length = ((u-x)**2+(v-y)**2)**.5
        return (u-x)/length, (v-y)/length

    def cross(a, b):
        return a[0]*b[1]-a[1]*b[0]

    ray = direction(tip)
    for a, b in combinations(sorted(set(adjacent)-{tip}), 2):
        u, v = direction(a), direction(b)
        if cross(u, ray) < 0:
            a, b, u, v = b, a, v, u
        if cross(u, ray) <= 1e-9 or cross(ray, v) <= 1e-9 or cross(u, v) < -1e-9:
            continue
        straight = abs(cross(u, v)) <= 1e-9 and u[0]*v[0]+u[1]*v[1] < 0
        # The two local angles must be consecutive, with no skipped interior ray.
        others = [direction(z) for z in adjacent if z not in (a, tip, b)]
        if any(cross(u, w) > 1e-9 and cross(w, v) > 1e-9 for w in others):
            continue
        yield {'kind': 'angular_pair', 'whole': angle(a, center, b),
               'parts': [angle(a, center, tip), angle(tip, center, b)],
               'center': center, 'toward': tip, 'arm': move.arm,
               'outer': [a, b], 'straight': straight, 'event': adjacent[tip]}


def schema(pair):
    return packet('partition', whole='straight_angle' if pair['straight'] else 'angle',
                  divider='ray', member_a='sector', member_b='sector')


def remember_pair(memory, pair):
    key = digest(pair)
    memory.record(key, pair, [('divider', pair['arm']), ('whole', pair['whole']),
                             ('origin', pair['center']), ('part', pair['parts'][0]),
                             ('part', pair['parts'][1])], 'observed', pair['event'])
    return key


def initial_move(world):
    # The attentional starting point is the given equality of two adjacent angles.
    # No names of points, opposite endpoint targets, or evaluation labels are used.
    found = set()
    for evidence in world.evidence:
        if evidence.relation != 'equal':
            continue
        a, b = json.loads(evidence.left), json.loads(evidence.right)
        if a[0] == b[0] == 'angle' and a[1] == b[1]:
            common = set(a[2:]) & set(b[2:])
            if len(common) == 1:
                found.add(Move(a[1], next(iter(common))))
    if len(found) != 1:
        raise ValueError('expected one initial local angle correspondence')
    return found.pop()


def start(world, model):
    """The first local composition and the recalled blend are available to all arms."""
    neighbors = neighborhood(world)
    first = initial_move(world)
    formed = list(open_arm(world, neighbors, first))
    if len(formed) != 1 or world.measure(*formed[0]['parts']) != 'equal':
        raise ValueError('the focus must open one pair of consecutive angles')
    pair = formed[0]
    memory = ElementMemory(model.encoder, digest(asdict(world)))
    key = remember_pair(memory, pair)
    # Instantiate a local triangle view only when the free endpoints are joined.
    left, right = (TriangleView(first.center, p, first.toward) for p in pair['outer'])
    recalled = []
    if all(p in neighbors[first.toward] for p in pair['outer']):
        binding = Alignment(left, right, 'included', 'included')
        recalled = model.recall(binding.cue(world))
        if recalled[0][1] > recalled[1][1]:
            name, _ = recalled[0]
            space = model.spaces[name]
            role, trace = model.encoder.open_path(model.encoder.vector(space),
                                                  ('oppositions', 'included', 'side'))
            if role in ('side1', 'side2', 'closing') and all(s['ties'] == 1 for s in trace):
                blend = {'kind': 'blend', 'memory': name, 'binding': asdict(binding),
                         'observed_cue': binding.cue(world).data(),
                         'opened_opposition': role, 'parent': key}
                members = [('opposite', view.sides()[role]) for view in (left, right)]
                members += [('common', first.arm), ('included', pair['parts'][0]),
                            ('included', pair['parts'][1])]
                memory.record(digest(blend), blend, members, 'hypothesis', 'vector_recall')
    return neighbors, first, pair, key, memory, recalled


def propose(memory, world, first_key, second_key):
    """Abstraction requires two observed groups and a shared physical element."""
    first, second = (memory.groups[k] for k in (first_key, second_key))
    if (first['arm'] != second['arm'] or first['center'] == second['center']
            or first['event'] != second['event']):
        return None
    left, right = schema(first), schema(second)
    common = {k: v for k, v in left.slots if right.fields().get(k) == v}
    # The role intersection contains no episode identifiers or inherited equalities.
    generic = packet('shared_partition', **common)
    memory.encoder.remember(generic)
    vector = memory.encoder.vector(generic)
    reopened = {}
    for role in common:
        value, info = memory.encoder.open(vector, role)
        if isinstance(value, str) and info['ties'] == 1:
            reopened[role] = value
    structure = {'kind': 'shared_partition', 'children': [first_key, second_key],
                 'shared_roles': common, 'link': 'same_segment_opposite_origins',
                 'schema': generic.data(), 'event': first['event'],
                 'reopened_roles': reopened, 'schema_vector': format(vector, 'x')}
    key = digest(structure)
    memory.record(key, structure, [('bridge', first['arm']),
                                  ('source_whole', first['whole']), ('target_whole', second['whole'])],
                  'observed', 'role_intersection')
    source = world.measure(*first['parts'])
    projected = None
    if (source and world.measure(*second['parts']) is None
            and reopened.get('member_a') == reopened.get('member_b') == 'sector'):
        projected = {'relation': source, 'members': second['parts'], 'status': 'question_not_fact',
                     'via': key, 'straight_context': second['straight']}
        memory.record(digest(projected), projected, [('member', obj) for obj in second['parts']],
                      'hypothesis', key)
    return {'group': key, 'structure': structure, 'question': projected}


MODES = ('frozen', 'vector', 'shuffled', 'symbolic', 'direct', 'random')


def order(memory, first, first_key, schedule, mode):
    """Same possible actions in every condition. Ties follow a common random schedule."""
    if mode not in MODES:
        raise ValueError('unknown treatment')
    probe = memory.probe(first_key, 'divider')
    arms = sorted({m.arm for m in schedule})
    shuffled = dict(zip(arms, arms[1:]+arms[:1]))
    def score(move):
        if mode == 'random':
            return 0.
        if mode == 'frozen':
            return memory.vsa.similarity(memory.identity(move.arm), probe)
        if mode == 'symbolic':
            return float(any(m.group == first_key and m.role == 'divider' and m.element == move.arm
                             for m in memory.records))
        if mode == 'direct':
            return float(first.arm == move.arm)
        element = shuffled[move.arm] if mode == 'shuffled' else move.arm
        return memory.vsa.similarity(memory.vector(element), probe)
    return sorted([(m, score(m)) for m in schedule], key=lambda item: -item[1])


def explore(world, model: VectorBlendMemory, schedule_seed: int, budget: int, trace=False):
    if budget < 1:
        raise ValueError('budget must be positive')
    neighbors, first, pair, key, initial, recalled = start(world, model)
    candidates = [m for m in moves(neighbors) if m != first]
    Random(schedule_seed).shuffle(candidates)
    results = {}
    for mode in MODES:
        memory = ElementMemory.load(initial.snapshot())
        memory.frozen = mode == 'frozen'
        plan = order(memory, first, key, candidates, mode)
        built, steps, result = [], [], None
        remaining = list(candidates)
        for index in range(1, min(len(plan), budget)+1):
            ranking = plan if index == 1 else order(memory, first, key, remaining, mode)
            move, score = ranking[0]
            remaining.remove(move)
            formed = list(open_arm(world, neighbors, move))
            if trace:
                steps.append({'move': asdict(move), 'score': score, 'formed': formed})
            for other in formed:
                built.append(other)
                other_key = remember_pair(memory, other)
                result = propose(memory, world, key, other_key)
                if result:
                    break
            if result:
                break
        outcome = {'moves': min(len(plan), budget) if result is None else index,
                   'initial_ties': sum(s == plan[0][1] for _, s in plan) if plan else 0,
                   'formed': built, 'bridge': result}
        if trace:
            outcome.update(steps=steps, snapshot=memory.snapshot(),
                           identity=digest(memory.identity(first.arm)),
                           after_first=digest(initial.vector(first.arm) if not memory.frozen
                                              else memory.identity(first.arm)),
                           after_exploration=digest(memory.vector(first.arm)),
                           reverse_recall=memory.recall(first.arm))
        results[mode] = outcome
    return {'first': pair, 'first_key': key, 'recalled': recalled, 'candidate_count': len(candidates),
            'initial': initial.snapshot() if trace else None, 'results': results}
