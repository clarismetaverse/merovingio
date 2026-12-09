"""User-level goal declarations and isolated evaluation annotations."""

from .attention import Goal
from NMerovingio.experiments.vector_blends.workspace import angle, segment


CASES = ('bisector_complete', 'median_transfer', 'scalene_bisector')
MODES = ('full', 'without_goal', 'goal_only', 'without_history')


def goals(names: dict[str, str]) -> list[Goal]:
    a, b, c, d = (names[key] for key in ('A', 'B', 'C', 'D'))
    # Specify the whole object and requested operation, never the expected parts.
    return [Goal('divisione_base', 'equal_partition', segment(a, b)),
            Goal('perpendicolarita', 'perpendicular', segment(c, d), segment(a, b)),
            Goal('divisione_angolo_vertice', 'equal_partition', angle(a, c, b))]


def expected_parts(names: dict[str, str]) -> dict[str, frozenset[str]]:
    """Evaluation-only oracle; not imported by the attention engine."""
    a, b, c, d = (names[key] for key in ('A', 'B', 'C', 'D'))
    return {'divisione_base': frozenset((segment(a, d), segment(b, d))),
            'perpendicolarita': frozenset((angle(a, d, c), angle(c, d, b))),
            'divisione_angolo_vertice': frozenset((angle(a, c, d), angle(d, c, b)))}


def is_target(row: dict, goal: Goal, expected: frozenset[str]) -> bool:
    return (frozenset(row['partition'].parts) == expected
            and row['task'].fields()['operation'] == goal.operation)
