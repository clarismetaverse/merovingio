"""Shared masks, sensory vocabulary, and a curriculum of annotated episodes.

The reference vocabulary is available before teaching. An episode associates
a subset of observed roles with one or more follow-up questions. Only those
associations change between stages. No test scene is used for teaching.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from itertools import combinations

from ..generative_memory.explore import Move, neighborhood, open_arm
from ..generative_memory.memory import digest
from ..generative_memory.scenes import episode
from ..vector_blends.workspace import World, segment

# Seven structural channels and two premise channels. Their masks stand for
# selective attention to descriptors, not deletion of edges from a Euclidean graph.
FEATURES = ('arms', 'base_parts', 'connector', 'two_cycles', 'apex_sectors',
            'foot_sectors', 'straight', 'side_match', 'apex_match')
# Prior descriptions of observable structures. These are deliberately fixed.
# No latent equality of the base, of angles at the foot or of base angles is read.
PRIOR = {
    'SAS': ('arms', 'two_cycles', 'connector', 'side_match', 'apex_match'),
    'opposition': ('arms', 'base_parts', 'side_match'),
    'apex_partition': ('arms', 'connector', 'apex_sectors'),
    'base_partition': ('base_parts', 'connector', 'straight'),
    'perpendicular': ('connector', 'foot_sectors', 'straight'),
}
QUESTIONS = {
    'SAS': 'I due triangoli si corrispondono per LAL?',
    'opposition': 'Gli angoli opposti ai due lati corrispondono?',
    'apex_partition': 'Quale raggio divide l’angolo al vertice?',
    'base_partition': 'Le due parti della base sono uguali?',
    'perpendicular': 'Gli angoli adiacenti formano due angoli retti?',
}
STAGES = ('inizio', 'I.4', 'I.5–6', 'I.9–10', 'I.11–12')


@dataclass(frozen=True)
class Lesson:
    proposition: str
    observations: tuple[str, ...]
    openings: tuple[str, ...]
    note: str


# Annotations abstracted from worked examples. They identify what was opened in
# that episode, not what must be inferred from its descriptors in a new scene.
LESSONS = (
    (),
    (Lesson('I.4', ('arms', 'two_cycles', 'side_match', 'apex_match'),
            ('SAS', 'opposition'), 'Due coppie di lati, angolo compreso e lati opposti.'),),
    (Lesson('I.5', ('arms', 'side_match', 'base_edge'), ('opposition',),
            'Nell’isoscele si passa dai lati uguali agli angoli alla base.'),
     Lesson('I.6', ('arms', 'base_angles_match', 'base_edge'), ('opposition',),
            'Il percorso inverso parte dagli angoli alla base.')),
    (Lesson('I.9', ('arms', 'side_match', 'connector', 'two_cycles', 'apex_sectors'),
            ('apex_partition', 'opposition'), 'Due triangoli con lato comune e divisione dell’angolo.'),
     Lesson('I.10', ('arms', 'side_match', 'apex_match', 'two_cycles', 'connector', 'base_parts'),
            ('SAS', 'apex_partition', 'base_partition'), 'La bisettrice collega vertice e base.')),
    (Lesson('I.11', ('base_parts', 'straight', 'base_match', 'connector', 'foot_sectors', 'two_cycles'),
            ('perpendicular', 'base_partition'), 'Due parti uguali sulla retta e angoli adiacenti.'),
     Lesson('I.12', ('radii', 'side_match', 'base_match', 'straight', 'connector', 'foot_sectors'),
            ('perpendicular', 'base_partition'), 'Raggi uguali e punto medio della corda.')),
)


def all_masks():
    for k in range(len(FEATURES)+1):
        yield from combinations(FEATURES, k)


def perceive(world: World, roles: dict[str, str]) -> dict[str, int]:
    """The same registered four points are used for every readout.

    Access to coordinates is restricted to v0.7's ordering/collinearity operator.
    Inputs contain premise marks only. No target, lesson, or geometric oracle.
    """
    a, b, c, d = (roles[k] for k in 'ABCD')
    graph = neighborhood(world)
    arms = a in graph[c] and b in graph[c]
    base = a in graph[d] and b in graph[d]
    link = d in graph[c]
    apex = list(open_arm(world, graph, Move(c, d))) if link else []
    foot = list(open_arm(world, graph, Move(d, c))) if link else []
    raw = {'arms': arms, 'base_parts': base, 'connector': link,
           'two_cycles': arms and base and link, 'apex_sectors': bool(apex),
           'foot_sectors': bool(foot), 'straight': any(p['straight'] for p in foot)}
    signs = {True: 1, False: -1}
    cues = {k: signs[v] for k, v in raw.items()}
    for key, value in [('side_match', world.measure(segment(a, c), segment(b, c)) if arms else None),
                       ('apex_match', world.measure(*apex[0]['parts']) if apex else None)]:
        if value is not None:
            cues[key] = {'equal': 1, 'unequal': -1}[value]
    return cues


def fixture(case='bisector_complete', variant=31):
    world, roles = episode(case, variant)
    if case == 'scalene_bisector':
        # The previous fixture's provenance label for inequality says isosceles.
        # Keep the explicitly given inequality with an accurate local source.
        from dataclasses import replace
        world = World(world.geometry, [replace(e, provenance='given_inequality')
                                      if e.relation == 'unequal' else e for e in world.evidence])
    return {'world': asdict(world), 'sha256': digest(asdict(world)), 'roles': roles,
            'cues': perceive(world, roles)}


def contract():
    return {'goals': [], 'features': FEATURES, 'prior': PRIOR, 'questions': QUESTIONS,
            'stages': STAGES, 'lessons': [[asdict(x) for x in group] for group in LESSONS],
            'masks': list(all_masks()),
            'scenes': {k: fixture(k) for k in ('bisector_complete', 'scalene_bisector', 'kite')}}
