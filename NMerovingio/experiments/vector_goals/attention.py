"""Goal-conditioned vector attention through opened angle-side oppositions.

Goal grounding and candidate construction are declared grammars. No proof tree,
target partition, or expected Generic Space is supplied to the ranker.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from hashlib import sha256
from itertools import combinations
import json

from NMerovingio.experiments.vector_composition.core import extract_groups
from NMerovingio.experiments.vector_blends.engine import VectorBlendMemory
from NMerovingio.experiments.vector_blends.memory import Packet, packet
from NMerovingio.experiments.vector_blends.workspace import Alignment, World, angle, segment


@dataclass(frozen=True)
class Goal:
    label: str
    operation: str
    object: str
    reference: str | None = None

    def cue(self) -> Packet:
        fields = {'operation': self.operation, 'object': self.object}
        if self.reference is not None:
            fields['reference'] = self.reference
        return packet('task', **fields)


@dataclass(frozen=True)
class Partition:
    kind: str
    whole: str
    parts: tuple[str, str]
    center: str
    boundaries: tuple[str, str]
    generator: str
    straight: bool
    events: tuple[str, ...]

    def tasks(self) -> tuple[Packet, ...]:
        tasks = [Goal('', 'equal_partition', self.whole).cue()]
        if self.kind == 'angle' and self.straight:
            # Declared interpretation of perpendicularity: explore equality of
            # adjacent parts of a straight angle. This is not a certified fact.
            tasks.append(Goal('', 'perpendicular', self.generator,
                              segment(*self.boundaries)).cue())
        return tuple(tasks)


def workspace_digest(world: World) -> str:
    return sha256(json.dumps(asdict(world), sort_keys=True).encode()).hexdigest()


def _straight(points: dict, a: str, center: str, b: str) -> bool:
    x, y = points[center]
    ax, ay = points[a][0]-x, points[a][1]-y
    bx, by = points[b][0]-x, points[b][1]-y
    scale = ((ax*ax+ay*ay)*(bx*bx+by*by))**.5
    return scale > 0 and abs(ax*by-ay*bx) <= 1e-9*scale and ax*bx+ay*by < 0


def partitions(world: World) -> list[Partition]:
    """Two-part angular sectors and two adjacent collinear segments.

    The grammar reads incidence and collinearity, not equal metric measures.
    Every partition is generated before a goal is supplied.
    """
    geometry = world.geometry
    groups = extract_groups(geometry)
    result = []
    for group in groups:
        if len(group.parts) != 2 or len(group.interior) != 1:
            continue
        a, b = group.boundaries
        result.append(Partition('angle', angle(a, group.center, b),
                                tuple(angle(*part) for part in group.parts),
                                group.center, group.boundaries, segment(group.center, group.interior[0]),
                                _straight(geometry.points, a, group.center, b), group.generator_events))
    neighbors = {point: [] for point in geometry.points}
    for edge in geometry.edges:
        neighbors[edge.start].append((edge.end, edge.event))
        neighbors[edge.end].append((edge.start, edge.event))
    for center, adjacent in neighbors.items():
        for (a, _), (b, _) in combinations(adjacent, 2):
            if not _straight(geometry.points, a, center, b):
                continue
            events = tuple(sorted({event for other, event in adjacent if other not in (a, b)}))
            result.append(Partition('segment', segment(a, b), (segment(a, center), segment(center, b)),
                                    center, (a, b), center, False, events))
    # Avoid counting reverse traversal as another attention target.
    unique = {(part.kind, part.whole, frozenset(part.parts)): part for part in result}
    return list(unique.values())


def focus_key(partition: Partition) -> str:
    return json.dumps([partition.kind, partition.whole, sorted(partition.parts)], separators=(',', ':'))


class GoalAttention:
    def __init__(self, dimensions: int = 8192, seed: int = 0):
        self.memory = VectorBlendMemory(dimensions, seed)
        self.encoder = self.memory.encoder
        self.plans: dict[str, list[dict]] = {}
        self.opening_errors = []
        # Open the shared Generic Spaces once. Exact packet fields are not used
        # as a fallback if vector decoding fails.
        for name, space in self.memory.spaces.items():
            vector = self.encoder.vector(space)
            plans = []
            for site in ('included', 'first_tip', 'second_tip'):
                site_value, site_trace = self.encoder.open_path(vector, ('oppositions', site, 'angle'))
                side_value, side_trace = self.encoder.open_path(vector, ('oppositions', site, 'side'))
                if (site_value not in ('included', 'first_tip', 'second_tip')
                        or side_value not in ('side1', 'side2', 'closing')
                        or any(step['ties'] != 1 for step in site_trace+side_trace)):
                    self.opening_errors.append({'memory': name, 'port': site})
                    continue
                plans.append({'angle_role': site_value, 'side_role': side_value,
                              'opening_trace': site_trace+side_trace})
            self.plans[name] = plans

    def prepare(self, world: World, active_events: tuple[str, ...]) -> list[dict]:
        """Candidate pool independent of the requested goal and evaluation labels."""
        parts = partitions(world)
        index = {(part.kind, frozenset(part.parts)): part for part in parts}
        history_query = self._event_vector(active_events)
        history_cache = {}
        result = []
        for row in self.memory.attend(world):
            binding: Alignment = row['alignment']
            for plan in self.plans[row['memory']]:
                for kind, role, accessor in (('angle', plan['angle_role'], 'angles'),
                                             ('segment', plan['side_role'], 'sides')):
                    pair = (getattr(binding.left, accessor)()[role], getattr(binding.right, accessor)()[role])
                    part = index.get((kind, frozenset(pair)))
                    if part is None:
                        continue
                    if part.events not in history_cache:
                        history_vector = self._event_vector(part.events)
                        history_cache[part.events] = (self.encoder.vsa.similarity(history_query, history_vector)
                                                      if history_query is not None and history_vector is not None else 0.)
                    for task in part.tasks():
                        result.append({**row, 'support': row['score'], 'partition': part,
                                       'task': task, 'task_vector': self.encoder.vector(task),
                                       'history': history_cache[part.events], 'port': plan,
                                       'relation_status': 'given_reactivation' if world.measure(*part.parts) == 'equal'
                                       else 'question_not_fact',
                                       'counterevidence': world.measure(*part.parts)})
        return result

    def _event_vector(self, events: tuple[str, ...]) -> int | None:
        if not events:
            return None
        return self.encoder.vsa.bundle(self.encoder.vector('construction_event:'+event) for event in events)

    def rank(self, pool: list[dict], goal: Goal, mode: str = 'full', goal_weight: float = .5) -> list[dict]:
        if mode not in ('full', 'without_goal', 'goal_only', 'without_history'):
            raise ValueError('unknown attention mode')
        if not 0 <= goal_weight <= 1:
            raise ValueError('goal_weight must be between zero and one')
        goal_vector = self.encoder.vector(goal.cue())
        task_scores = {}
        rows = []
        for candidate in pool:
            task = candidate['task']
            if task not in task_scores:
                task_scores[task] = self.encoder.vsa.similarity(goal_vector, candidate['task_vector'])
            relevance = task_scores[task]
            if mode == 'without_goal':
                score = .8*candidate['support']+.2*candidate['history']
            elif mode == 'goal_only':
                score = relevance
            elif mode == 'without_history':
                score = goal_weight*relevance+(1-goal_weight)*candidate['support']
            else:
                score = goal_weight*relevance+(1-goal_weight)*(.8*candidate['support']+.2*candidate['history'])
            rows.append({**candidate, 'score': score, 'goal_similarity': relevance})
        return sorted(rows, key=lambda row: -row['score'])

    def describe(self, row: dict, goal: Goal, world: World) -> dict:
        part = row['partition']
        addressed = row['task'] == goal.cue()
        return {'goal': asdict(goal), 'selected_memory': row['memory'],
                'binding_hypothesis': asdict(row['alignment']), 'focused_partition': asdict(part),
                'opened_opposition': row['port'], 'selected_task': row['task'].data(),
                'scores': {'combined': row['score'], 'blend_support': row['support'],
                           'goal': row['goal_similarity'], 'history': row['history']},
                'focused_relation': {'left': part.parts[0], 'right': part.parts[1], 'proposed_relation': 'equal',
                                     'status': row['relation_status'], 'counterevidence': row['counterevidence']},
                'goal_addressed': addressed,
                'goal_status': ('unaddressed_goal' if not addressed else
                                'unverified_perpendicularity' if goal.operation == 'perpendicular'
                                else row['relation_status']),
                'evidence': [asdict(item) for item in world.evidence], 'certified_relations': []}
